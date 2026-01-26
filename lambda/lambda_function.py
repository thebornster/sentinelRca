import json
import boto3
from parser import parse_logs
from anomaly import detect_anomalies
from correlation import correlate_events
from llm_rca import generate_rca

s3 = boto3.client("s3")

def lambda_handler(event, context):
    record = event["Records"][0]
    bucket = record["s3"]["bucket"]["name"]
    key = record["s3"]["object"]["key"]

    print(f"Processing file: {bucket}/{key}")

    response = s3.get_object(Bucket=bucket, Key=key)
    raw_data = response["Body"].read().decode("utf-8")

    # Parse
    events = parse_logs(raw_data)
    print(f"Parsed {len(events)} events")

    # Anomaly
    anomalies = detect_anomalies(events)
    print("Anomalies:", anomalies)

    # Correlate
    correlated = correlate_events(events)
    print("Correlation result:", json.dumps(correlated, indent=2))

    # RCA
    try:
        print("Calling LLM")
        rca_summary = generate_rca(anomalies, correlated)
    except Exception as e:
        print("LLM failed:", e)
        rca_summary = "LLM failed"

    output_bucket = "sentinel-rca-logs-output"
    output_key = key.replace(".jsonl", "_rca.json")  # same name, but _rca.json

    output_body = {
        "total_events": len(events),
        "anomalies": anomalies,
        "correlated_events": correlated,
        "rca_summary": rca_summary
    }

    s3.put_object(
        Bucket=output_bucket,
        Key=output_key,
        Body=json.dumps(output_body, indent=2)
    )

    print(f"RCA saved to s3://{output_bucket}/{output_key}")



    return {
        "statusCode": 200,
        "body": json.dumps({
            "total_events": len(events),
            "anomalies": anomalies,
            "correlated": correlated,
            "rca_summary": rca_summary
        })
    }
