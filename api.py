from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from elasticsearch import Elasticsearch
import ollama
import re
from datetime import datetime

app = FastAPI()

# ----------------------------
# CORS (REQUIRED FOR FRONTEND)
# ----------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# Elasticsearch
# ----------------------------

es = Elasticsearch(
    "http://127.0.0.1:9200",
    basic_auth=("elastic", "Cys1CYsf")
)

INDEX_NAME = "linux-auth-logs"

ALLOWED_FIELDS = [
    "process",
    "log_message",
    "@timestamp",
    "host.name",
    "pid"
]

# ----------------------------
# Session Memory (SERVER-SIDE)
# ----------------------------

session = {
    "last_kql": None,
    "history": []
}

# ----------------------------
# Request Model
# ----------------------------

class QueryRequest(BaseModel):
    question: str

# ----------------------------
# Intent Detection
# ----------------------------

def classify_intent(text: str):
    followups = ["also", "only", "exclude", "what about", "same", "now"]
    return "follow_up" if any(k in text.lower() for k in followups) else "new"

# ----------------------------
# LLM → KQL
# ----------------------------

def generate_kql(user_input: str):
    system_prompt = """
You generate ONLY Elasticsearch KQL.

Rules:
- One line
- No explanations
- No markdown
- No pipes
- No index=
- Only allowed fields

Allowed fields:
process, log_message, @timestamp, host.name, pid

Examples:
process: "sshd*" AND log_message: "*authentication failure*"
@timestamp >= "2005-07-02T00:00:00Z" AND @timestamp < "2005-07-03T00:00:00Z"
"""

    res = ollama.chat(
        model="qwen2.5:7b-instruct-q4_0",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )

    kql = res["message"]["content"].strip()
    kql = re.sub(r"```|index=.*?&query=", "", kql)
    kql = re.sub(r"\s+", " ", kql)

    if not any(f in kql for f in ALLOWED_FIELDS):
        raise ValueError("Invalid KQL")

    return kql

# ----------------------------
# Elasticsearch Search
# ----------------------------

def run_search(kql: str):
    return es.search(
        index=INDEX_NAME,
        body={
            "query": {"query_string": {"query": kql}},
            "size": 50
        }
    )

# ----------------------------
# Summary Generator
# ----------------------------

def generate_summary(events, total):
    processes = list({e["process"] for e in events if e.get("process")})

    prompt = f"""
You are a SOC analyst.

Total events: {total}
Processes involved: {processes}

Write a concise 3-line investigation summary.
"""

    res = ollama.chat(
        model="qwen2.5:7b-instruct-q4_0",
        messages=[{"role": "user", "content": prompt}]
    )

    return res["message"]["content"]

# ----------------------------
# API Endpoint
# ----------------------------

@app.post("/query")
def query_logs(req: QueryRequest):
    try:
        intent = classify_intent(req.question)

        if intent == "follow_up" and session["last_kql"]:
            new_kql = generate_kql(req.question)
            final_kql = f"{session['last_kql']} AND {new_kql}"
        else:
            final_kql = generate_kql(req.question)

        res = run_search(final_kql)

    except Exception:
        # Fallback to last known-good query
        if session["last_kql"]:
            final_kql = session["last_kql"]
            res = run_search(final_kql)
        else:
            return {
                "kql": "",
                "total_hits": 0,
                "events": [],
                "summary": "No valid query could be generated."
            }

    hits = res["hits"]["hits"]
    total = res["hits"]["total"]["value"]

    events = []
    for h in hits:
        src = h["_source"]

        ts = src.get("@timestamp")
        try:
            if ts:
                ts = datetime.fromisoformat(ts.replace("Z", "")).isoformat()
        except Exception:
            ts = ts

        events.append({
            "timestamp": ts,
            "process": src.get("process"),
            "message": src.get("log_message"),
            "host": src.get("host", {}).get("name"),
            "pid": src.get("pid")
        })

    summary = generate_summary(events, total) if events else "No significant events found."

    session["last_kql"] = final_kql
    session["history"].append(req.question)

    return {
        "kql": final_kql,
        "total_hits": total,
        "events": events[:10],  # UI-safe limit
        "summary": summary
    }
