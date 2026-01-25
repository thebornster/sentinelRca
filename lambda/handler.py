import json
import boto3
from parser import parse_logs
from anomaly import detect_anomalies

s3 = boto3.client("s3")

def lambda_handler(event, context):
    record = event["Records"][0]
    bucket = record["s3"]["bucket"]["name"]
    key = record["s3"]["object"]["key"]

    response = s3.get_object(Bucket=bucket, Key=key)
    raw_data = response["Body"].read().decode("utf-8")

    events = parse_logs(raw_data)
    anomalies = detect_anomalies(events)

    print("Detected anomalies:")
    print(anomalies)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "total_events": len(events),
            "anomalies": anomalies
        })
    }

