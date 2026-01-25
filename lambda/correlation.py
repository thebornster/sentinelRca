from collections import defaultdict
from datetime import datetime

def parse_timestamp(ts: str):
    # handles ISO 8601 timestamps with Z
    try:
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        # fallback for slightly different formats
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def correlate_events(events):
    grouped = defaultdict(list)

    for event in events:
        rid = event.get("request_id", "no_id")
        grouped[rid].append(event)

    # sort each list by timestamp
    for rid, ev_list in grouped.items():
        ev_list.sort(key=lambda x: parse_timestamp(x["timestamp"]))

    return grouped
