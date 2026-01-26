from collections import defaultdict

def detect_anomalies(events):
    """
    Detects:
    - Requests with many errors
    - Services with many errors
    """
    service_errors = defaultdict(int)
    request_errors = defaultdict(int)

    for e in events:
        if e["level"] == "ERROR":
            service_errors[e["service"]] += 1
            request_errors[e.get("request_id", "unknown")] += 1

    anomalies = {
        "service_error_counts": dict(service_errors),
        "request_error_counts": dict(request_errors),
        "suspicious_requests": {
            rid: count for rid, count in request_errors.items() if count >= 2
        }
    }

    return anomalies
