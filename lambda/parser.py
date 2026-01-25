import json

REQUIRED_FIELDS = {"timestamp", "service", "level", "message"}

def parse_logs(raw_text):
    """
    Parses JSON Lines logs into a list of structured events.
    Skips lines that are invalid JSON or missing required fields.
    """
    events = []

    for line_num, line in enumerate(raw_text.splitlines(), start=1):
        if not line.strip():
            continue  # skip empty lines

        try:
            event = json.loads(line)

            # Skip lines missing required fields
            if not REQUIRED_FIELDS.issubset(event):
                print(f"Skipping line {line_num}: missing fields")
                continue

            events.append(event)

        except json.JSONDecodeError:
            print(f"Skipping line {line_num}: invalid JSON")

    return events

