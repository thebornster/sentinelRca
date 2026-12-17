# Sentinel RCA

A serverless, event-driven software system designed to simulate modern engineering team workflows and analyze system failures in production environments.

## Project Overview

The system automatically processes system log files stored in AWS S3, detects anomalies, correlates events across system components, and generates human-readable root cause explanations using Large Language Models (LLMs).

## Directory Structure

```
sentinelRca/
├── lambda/
│   ├── lambda_function.py
│   ├── parser.py
│   ├── anomaly.py
│   ├── correlation.py
│   └── llm_rca.py
├── samples/
│   ├── example.jsonl
│   └── example_expected.json
├── tests/
├── requirements.txt
└── README.md
```

## Components

1. **Log Storage**: AWS S3 buckets for input (`sentinel-rca-logs-input`) and output (`sentinel-rca-logs-output`) logs.
2. **Compute**: AWS Lambda functions (in `lambda/`) triggered by S3 events.
3. **Parsing**: `parser.py` parses JSON Lines log files into structured events.
4. **Anomaly Detection**: `anomaly.py` identifies error spikes or unusual patterns.
5. **Correlation**: `correlation.py` groups events by `request_id` and sorts by timestamp.
6. **RCA Generation**: `llm_rca.py` calls OpenAI LLM API to produce a human-readable root cause analysis.
7. **Output**: Results are stored back in S3 in JSON format.

## Setup Instructions

1. **Clone repository**

```bash
git clone https://github.com/thebornster/sentinelRca.git
cd sentinelRca
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Set environment variables for LLM**

```bash
export OPENAI_API_KEY=<your_api_key>
export OPENAI_MODEL=gpt-4
```

4. **Configure AWS Lambda**

* Create Lambda functions using code in `lambda/`
* Set input and output S3 buckets
* Add environment variables for OpenAI API key
* Attach IAM roles with `s3:GetObject` and `s3:PutObject` permissions

5. **Deploy Lambda functions**

* Upload code zip to AWS Lambda or deploy via CI/CD
* Set S3 triggers for input bucket

## Tests

The tests run offline: S3 and the OpenAI call are mocked.

```bash
pip install pytest
python -m pytest tests
```

`samples/example.jsonl` is a small log with a payments failure that cascades
into the API gateway, plus one invalid line and one line missing a field.
`samples/example_expected.json` is the output the Lambda writes for it, with
the LLM summary replaced by `"mocked RCA"`.

## Usage

* Upload JSONL log files to `sentinel-rca-logs-input` S3 bucket
* Lambda triggers automatically
* RCA analysis JSON will be saved in `sentinel-rca-logs-output`
* Logs in CloudWatch show parsed events, anomalies, correlation, and RCA summary

## Notes

* Python Lambda code resides in `lambda/`
* Input files must be in JSON Lines format (`.jsonl`)
* RCA summary uses OpenAI API; ensure environment variables are set
* Output JSON is formatted and stored in the output S3 bucket
