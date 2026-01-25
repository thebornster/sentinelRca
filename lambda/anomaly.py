from collections import defaultdict

ERROR_THRESHOLD = 2  # Change based on testing

def detect_anomalies(events):
    """
    Rule based anomaly detection
      Counts error events per service
      Flags services with error count >= threshold
    """
    error_counts = defaultdict(int)

    for event in events:
        if event.get("level") == "ERROR":
            error_counts[event["service"]] += 1

    anomalies = {
        service: count
        for service, count in error_counts.items()
        if count >= ERROR_THRESHOLD
    }

    return anomalies

