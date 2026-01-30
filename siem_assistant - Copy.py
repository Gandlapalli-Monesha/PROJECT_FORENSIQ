"""

from elasticsearch import Elasticsearch
import requests
import json

class SIEMAssistant:
    def __init__(self, es_url, es_user, es_pass, ollama_url="http://localhost:11434"):
        # Connect to Elasticsearch
        self.es = Elasticsearch(es_url, basic_auth=(es_user, es_pass))
        self.ollama_url = ollama_url
        self.context = []  # Context manager for multi-turn queries

    # --- NLP Parser + Query Generator ---
    def translate_to_kql(self, user_input: str) -> str:
        # Preserve context (append previous queries)
        full_prompt = (
            "You are a SIEM expert. Translate this request into a Kibana KQL query. "
            "ONLY return the query, no explanation.\n"
            f"Conversation history: {self.context}\n"
            f"User request: {user_input}"
        )

        response = requests.post(
            f"{self.ollama_url}/api/generate",
            json={"model": "llama3", "prompt": full_prompt},
            stream=True
        )

        kql_query = ""
        for line in response.iter_lines():
            if line:
                data = json.loads(line.decode("utf-8"))
                kql_query += data.get("response", "")
        return kql_query.strip()

    # --- SIEM Connector ---
    def search_logs(self, index: str, kql_query: str, size: int = 20):
        try:
            results = self.es.search(index=index, q=kql_query, size=size)
            hits = results["hits"]["hits"]
            if not hits:
                return None  # No results found
            return [hit["_source"] for hit in hits]
        except Exception as e:
            return f"Error running query: {e}"

    # --- Response Formatter ---
    def format_response(self, logs):
        if logs is None:
            return "No matching results found for your query."
        elif isinstance(logs, str):  # error message
            return logs
        else:
            # Format as a simple table-like output
            formatted = "\n".join([json.dumps(log, indent=2) for log in logs])
            return f"Found {len(logs)} results:\n{formatted}"

    # --- Main Interaction ---
    def ask(self, user_input: str, index: str):
        # Step 1: Translate
        kql_query = self.translate_to_kql(user_input)
        if not kql_query:
            return "Could not generate a valid query from your request."

        # Step 2: Search
        logs = self.search_logs(index, kql_query)

        # Step 3: Format response
        response = self.format_response(logs)

        # Step 4: Update context
        self.context.append({"user": user_input, "query": kql_query})

        return response


# --- Example Usage ---
if __name__ == "__main__":
    assistant = SIEMAssistant(
        es_url="http://localhost:9200",
        es_user="elastic",
        es_pass="Cys1CYsf"
    )

    while True:
        user_input = input("\nAsk a question (or type 'exit'): ")
        if user_input.lower() == "exit":
            break
        answer = assistant.ask(user_input, index="updated_my_project_sample_logs")
        print("\nAssistant:\n", answer)

"""

"""
from elasticsearch import Elasticsearch
import json

# Connect to Elasticsearch
es = Elasticsearch(
    "http://localhost:9200",
    basic_auth=("elastic", "Cys1CYsf")
)

def search_kql(kql_query):
    body = {
        "query": {
            "query_string": {
                "query": kql_query
            }
        },
        "size": 10
    }

    response = es.search(index="linux-auth-logs", body=body)

    hits = response["hits"]["hits"]

    for hit in hits:
        print(hit["_source"])

    print(f"\nTotal Hits: {response['hits']['total']['value']}")

# Test manually
if __name__ == "__main__":
    search_kql('log_message:"authentication failure"')
"""

"""

from elasticsearch import Elasticsearch
import ollama
import sys

# ----------------------------
# Elasticsearch Connection
# ----------------------------

es = Elasticsearch(
    "http://localhost:9200",
    basic_auth=("elastic", "Cys1CYsf")
)

INDEX_NAME = "linux-auth-logs"


# ----------------------------
# LLM → KQL Generator
# ----------------------------

"""
"""

def generate_kql(user_input):
    system_prompt = """
You are a strict Elasticsearch KQL generator.

Rules:
- Generate Elasticsearch KQL only.
- Do NOT use pipes (|).
- Do NOT use Azure Kusto syntax.
- Do NOT include markdown.
- Do NOT include explanations.
- Only output a single-line KQL query.

Index: linux-auth-logs

Allowed fields:
- process
- outcome
- log_message
- @timestamp
- host.hostname
- pid

Valid example:
process : "sshd(pam_unix)" AND outcome : "failure"
"""

    response = ollama.chat(
        model="phi3:mini",  # or change to your Colab API later
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )

    raw_output = response["message"]["content"].strip()

    # --- CLEANUP LAYER ---
    # Remove markdown formatting
    raw_output = raw_output.replace("```", "").strip()

    # Remove accidental pipes
    if "|" in raw_output:
        raw_output = raw_output.split("|")[0].strip()

    # Basic safety check
    if "process" not in raw_output and "outcome" not in raw_output:
        print("⚠ Model generated unsafe output. Using fallback query.")
        return 'process : "sshd(pam_unix)" AND outcome : "failure"'

    return raw_output



# ----------------------------
# Elasticsearch Query Executor
# ----------------------------

def search_kql(kql_query):
    try:
        body = {
            "query": {
                "query_string": {
                    "query": kql_query
                }
            },
            "size": 10
        }

        response = es.search(index=INDEX_NAME, body=body)
        hits = response["hits"]["hits"]

        print("\nGenerated KQL:")
        print(kql_query)

        print("\nTop Results:\n")

        if not hits:
            print("No results found.")
        else:
            for hit in hits:
                print(hit["_source"])
                print("-" * 80)

        print(f"\nTotal Hits: {response['hits']['total']['value']}")

    except Exception as e:
        print("\nError executing query:")
        print(e)


# ----------------------------
# Main Execution Loop
# ----------------------------

if __name__ == "__main__":
    print("=== SIEM NLP Assistant ===")

    user_question = input("\nAsk a security question: ")

    if not user_question.strip():
        print("Empty input. Exiting.")
        sys.exit()

    kql = generate_kql(user_question)

    search_kql(kql)

"""




#FINAL SCRIPT
from elasticsearch import Elasticsearch
import ollama
import sys
import re

# ----------------------------
# Elasticsearch Connection
# ----------------------------

es = Elasticsearch(
    "http://localhost:9200",
    basic_auth=("elastic", "Cys1CYsf")
)

INDEX_NAME = "linux-auth-logs"

ALLOWED_FIELDS = [
    "process",
    "outcome",
    "log_message",
    "@timestamp",
    "host.hostname",
    "pid"
]

# ----------------------------
# LLM → KQL Generator
# ----------------------------

def generate_kql(user_input):

    system_prompt = """
You are a strict Elasticsearch KQL generator.

Rules:
- Generate Elasticsearch KQL only.
- Single line only.
- No markdown.
- No explanations.
- No pipes (|).
- No index= syntax.
- Only use allowed fields.

Allowed fields:
process, outcome, log_message, @timestamp, host.hostname, pid

Example:
process : "sshd(pam_unix)" AND outcome : "failure"
"""

    response = ollama.chat(
        model="phi3:mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )

    raw_output = response["message"]["content"].strip()

    # ----------------------------
    # CLEANING LAYER
    # ----------------------------

    # Remove markdown blocks
    raw_output = raw_output.replace("```", "").strip()

    # Remove accidental pipes or anything after them
    if "|" in raw_output:
        raw_output = raw_output.split("|")[0].strip()

    # Remove index= syntax if model adds it
    raw_output = re.sub(r'index=.*?&query=', '', raw_output)

    # Remove weird whitespace
    raw_output = re.sub(r'\s+', ' ', raw_output)

    # ----------------------------
    # VALIDATION LAYER
    # ----------------------------

    if not any(field in raw_output for field in ALLOWED_FIELDS):
        print("⚠ Unsafe model output. Using fallback.")
        return 'process : "sshd(pam_unix)" AND outcome : "failure"'

    return raw_output


# ----------------------------
# Elasticsearch Query Executor
# ----------------------------

def search_kql(kql_query):
    try:
        body = {
            "query": {
                "query_string": {
                    "query": kql_query
                }
            },
            "size": 10
        }

        response = es.search(index=INDEX_NAME, body=body)
        hits = response["hits"]["hits"]

        print("\nGenerated KQL:")
        print(kql_query)

        print("\nTop Results:\n")

        if not hits:
            print("No results found.")
        else:
            for hit in hits:
                print(hit["_source"])
                print("-" * 80)

        print(f"\nTotal Hits: {response['hits']['total']['value']}")

    except Exception as e:
        print("\nError executing query:")
        print(e)


# ----------------------------
# Main Execution Loop
# ----------------------------

if __name__ == "__main__":
    print("=== SIEM NLP Assistant (Stable v0.1) ===")

    user_question = input("\nAsk a security question: ")

    if not user_question.strip():
        print("Empty input. Exiting.")
        sys.exit()

    kql = generate_kql(user_question)
    search_kql(kql)
