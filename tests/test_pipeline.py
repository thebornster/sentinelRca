import io
import json
import sys
import types
from pathlib import Path
from unittest import mock

from anomaly import detect_anomalies
from correlation import correlate_events
from parser import parse_logs

SAMPLES = Path(__file__).resolve().parents[1] / "samples"


def load_events():
    return parse_logs((SAMPLES / "example.jsonl").read_text())


def test_parser_skips_invalid_json_and_missing_fields():
    events = load_events()
    assert len(events) == 7
    assert all({"timestamp", "service", "level", "message"} <= e.keys() for e in events)


def test_parser_ignores_blank_lines():
    assert parse_logs("\n   \n") == []


def test_anomaly_counts_errors_per_service_and_request():
    anomalies = detect_anomalies(load_events())
    assert anomalies["service_error_counts"] == {"payments": 2, "api-gateway": 1}
    assert anomalies["request_error_counts"] == {"req-1": 2, "req-3": 1}
    assert anomalies["suspicious_requests"] == {"req-1": 2}


def test_correlation_groups_by_request_and_sorts_by_time():
    grouped = correlate_events(load_events())
    assert set(grouped) == {"req-1", "req-2", "req-3", "no_id"}
    services = [e["service"] for e in grouped["req-1"]]
    assert services == ["api-gateway", "orders", "payments", "api-gateway"]


def test_correlation_accepts_offset_timestamps():
    events = [
        {"timestamp": "2026-01-25T20:00:02+00:00", "service": "a", "level": "INFO", "message": "x", "request_id": "r"},
        {"timestamp": "2026-01-25T20:00:01+00:00", "service": "b", "level": "INFO", "message": "y", "request_id": "r"},
    ]
    assert [e["service"] for e in correlate_events(events)["r"]] == ["b", "a"]


def test_generate_rca_parses_openai_response_without_network():
    import llm_rca

    body = json.dumps({"choices": [{"message": {"content": "  pool exhausted in payments  "}}]}).encode()
    fake = mock.MagicMock()
    fake.__enter__.return_value = io.BytesIO(body)
    with mock.patch("llm_rca.urllib.request.urlopen", return_value=fake) as urlopen:
        assert llm_rca.generate_rca({"a": 1}, {"r": []}) == "pool exhausted in payments"
    sent = json.loads(urlopen.call_args.args[0].data)
    assert "senior site reliability engineer" in sent["messages"][0]["content"]


def test_handler_matches_expected_output():
    fake_s3 = mock.MagicMock()
    fake_s3.get_object.return_value = {"Body": io.BytesIO((SAMPLES / "example.jsonl").read_bytes())}
    with mock.patch.dict(sys.modules, {"boto3": types.SimpleNamespace(client=lambda _: fake_s3)}):
        sys.modules.pop("lambda_function", None)
        import lambda_function

        with mock.patch.object(lambda_function, "generate_rca", return_value="mocked RCA"):
            event = {"Records": [{"s3": {"bucket": {"name": "in"}, "object": {"key": "example.jsonl"}}}]}
            lambda_function.lambda_handler(event, None)

    put = fake_s3.put_object.call_args.kwargs
    assert put["Bucket"] == "sentinel-rca-logs-output"
    assert put["Key"] == "example_rca.json"
    expected = json.loads((SAMPLES / "example_expected.json").read_text())
    assert json.loads(put["Body"]) == expected
