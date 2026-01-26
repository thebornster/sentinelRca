import os
import json
import urllib.request

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

def generate_rca(anomalies, correlated_events):
    prompt = build_prompt(anomalies, correlated_events)

    url = "https://api.openai.com/v1/chat/completions"

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 500
    }

    data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}"
        }
    )

    with urllib.request.urlopen(req, timeout=20) as resp:
        result = json.loads(resp.read().decode("utf-8"))

    return result["choices"][0]["message"]["content"].strip()

def build_prompt(anomalies, correlated_events):
    anomalies_json = json.dumps(anomalies, indent=2)
    events_json = json.dumps(correlated_events, indent=2)

    return f"""
You are a senior site reliability engineer.

Analyze the following production log data and provide a concise root cause analysis.

Detected anomalies:
{anomalies_json}

Correlated events grouped by request_id:
{events_json}

Your response should include:
1. Likely root cause
2. Affected services
3. Failure propagation path
4. Whether this was systemic or isolated
5. Suggested remediation steps
"""
