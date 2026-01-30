from elasticsearch import Elasticsearch
import ollama
import sys
import re

# ----------------------------
# Elasticsearch Connection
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
# Session State (Context Memory)
# ----------------------------

session = {
    "last_kql": None,
    "history": []
}

# ----------------------------
# Intent Classification
# ----------------------------

def classify_intent(user_input):
    follow_up_keywords = [
        "also", "what about", "only", "exclude",
        "filter", "same", "now", "then"
    ]

    if any(k in user_input.lower() for k in follow_up_keywords):
        return "follow_up"

    return "new_query"

# ----------------------------
# LLM → KQL Generator
# ----------------------------

def generate_kql(user_input):

    system_prompt = """
You are a strict Elasticsearch KQL generator.

Rules:
- Output ONLY valid Elasticsearch KQL
- Single line
- No explanations
- No markdown
- No pipes (|)
- No index= syntax
- Use only allowed fields

Allowed fields:
process, log_message, @timestamp, host.name, pid

Examples:
process: "sshd*" AND log_message: "*authentication failure*"
@timestamp >= "2005-07-02T00:00:00Z" AND @timestamp < "2005-07-03T00:00:00Z"
"""

    response = ollama.chat(
        model="qwen2.5:7b-instruct-q4_0",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )

    raw_output = response["message"]["content"].strip()

    # ----------------------------
    # Cleaning Layer
    # ----------------------------

    raw_output = raw_output.replace("```", "").strip()

    if "|" in raw_output:
        raw_output = raw_output.split("|")[0].strip()

    raw_output = re.sub(r'index=.*?&query=', '', raw_output)
    raw_output = re.sub(r'\s+', ' ', raw_output)

    # ----------------------------
    # Validation
    # ----------------------------

    if not any(field in raw_output for field in ALLOWED_FIELDS):
        raise ValueError("Model produced invalid KQL")

    return raw_output

# ----------------------------
# Elasticsearch Query Executor
# ----------------------------

def search_kql(kql_query):
    body = {
        "query": {
            "query_string": {
                "query": kql_query
            }
        },
        "size": 10
    }

    response = es.search(index=INDEX_NAME, body=body)
    return response

# ----------------------------
# Result Normalisation
# ----------------------------

def normalise_hit(hit):
    src = hit["_source"]
    return {
        "timestamp": src.get("@timestamp"),
        "process": src.get("process"),
        "message": src.get("log_message"),
        "host": src.get("host", {}).get("name"),
        "pid": src.get("pid")
    }

# ----------------------------
# AI Summary Generator
# ----------------------------

def generate_summary(events, user_question, total_hits):

    processes = list(
        set(e["process"] for e in events if e["process"])
    )

    summary_prompt = f"""
You are a SOC analyst.

User question:
{user_question}

Findings:
Total matching events: {total_hits}
Processes involved: {processes}

Write a short investigation summary (3–4 lines).
"""

    response = ollama.chat(
        model="qwen2.5:7b-instruct-q4_0",
        messages=[{"role": "user", "content": summary_prompt}]
    )

    return response["message"]["content"]

# ----------------------------
# Main Loop (Multi-Turn)
# ----------------------------

if __name__ == "__main__":

    print("=== SIEM NLP Assistant (Stable v0.2) ===")
    print("Type 'reset' to clear context, 'exit' to quit.")

    while True:

        user_question = input("\nAsk a security question: ").strip()

        if not user_question:
            continue

        if user_question.lower() == "exit":
            print("Exiting.")
            break

        if user_question.lower() == "reset":
            session["last_kql"] = None
            session["history"].clear()
            print("Session reset.")
            continue

        try:
            intent = classify_intent(user_question)

            if intent == "follow_up" and session["last_kql"]:
                new_kql = generate_kql(user_question)
                final_kql = f"{session['last_kql']} AND {new_kql}"
            else:
                final_kql = generate_kql(user_question)

            response = search_kql(final_kql)
            hits = response["hits"]["hits"]
            total_hits = response["hits"]["total"]["value"]

            events = [normalise_hit(h) for h in hits]

            print("\nGenerated KQL:")
            print(final_kql)

            print("\nSample Results:")
            for e in events:
                print(e)
                print("-" * 60)

            print(f"\nTotal Hits: {total_hits}")

            if events:
                summary = generate_summary(events, user_question, total_hits)
                print("\nAI Summary:")
                print(summary)

            session["last_kql"] = final_kql
            session["history"].append(user_question)

        except Exception as e:
            print("Error:", e)
