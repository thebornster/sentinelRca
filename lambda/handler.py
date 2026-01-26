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

    response = s3.get_object(Bucket=bucket, Key=key)
    raw_data = response["Body"].read().decode("utf-8")

    events = parse_logs(raw_data)
    anomalies = detect_anomalies(events)

    print("Detected anomalies:")
    print(anomalies)
    

    correlated = correlate_events(events)
    print("Correlated events by request_id:")
    for rid, ev_list in correlated.items():
        print(rid, ev_list)
    
    # Generate RCA summary using LLM
    rca_summary = generate_rca(anomalies, correlated)
    print("Generated RCA Summary:")
    print(rca_summary)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "total_events": len(events),
            "anomalies": anomalies, 
            "correlated_events": {
                rid: [e for e in ev_list] for rid, ev_list in correlated.items()
                },
            "rca_summary": rca_summary
        })
    }


