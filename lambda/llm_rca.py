import os
import json
from typing import Dict, List

# temporary placeholder
def generate_rca(
    anomalies: Dict[str, int],
    correlated_events: Dict[str, List[dict]]
) -> str:
    """
    Uses an LLM to generate a root cause analysis summary
    """

    prompt = build_prompt(anomalies, correlated_events)

    return f"RCA SUMMARY (stub)\n\n{prompt[:500]}..."


def build_prompt(anomalies, correlated_events):
    return f"""
You are a senior site reliability engineer.

Analyze the following production log data and provide a concise root cause analysis.

Detected anomalies:
{json.dumps(anomalies, indent=2)}

Correlated events grouped by request_id:
{json.dumps(correlated_events, indent=2)}

Your response should include:
1. Likely root cause
2. Affected services
3. Failure propagation path
4. Whether this was systemic or isolated
5. Suggested remediation steps
"""
