"""Use the pinned SDK with a mock transport. No request leaves this process."""

import json

import httpx2
import openai
import pytest

from app import analysis, service
from app.diagnostics import failure_category

PRIVATE = "Private-Example-Token"


@pytest.mark.parametrize(
    ("status", "code", "kind", "param", "expected"),
    [
        (401, "invalid_api_key", None, None, "key_rejected"),
        (401, None, None, None, "authentication"),
        (403, None, None, None, "permission_denied"),
        (404, "model_not_found", None, None, "model_unavailable"),
        (404, None, None, None, "resource_unavailable"),
        (429, "credit_balance_exhausted", "insufficient_quota", None, "credits_exhausted"),
        (429, "project_spend_limit_exceeded", "insufficient_quota", None, "project_spend_limit"),
        (429, "api_key_spend_limit_exceeded", None, None, "key_spend_limit"),
        (429, None, "insufficient_quota", None, "quota"),
        (429, None, "rate_limit_error", None, "rate_limit"),
        (429, PRIVATE, PRIVATE, PRIVATE, "limit_unspecified"),
        (400, "invalid_json_schema", None, None, "schema_rejected"),
        (400, None, None, "text.format.schema", "schema_rejected"),
        (400, None, None, "model", "model_rejected"),
        (400, PRIVATE, PRIVATE, PRIVATE, "request_rejected"),
        (503, None, None, None, "provider_server"),
    ],
)
def test_status_is_categorised_without_echoing_fields(status, code, kind, param, expected):
    response = httpx2.Response(status, request=httpx2.Request("POST", "https://provider.invalid"))
    error = openai.APIStatusError(
        PRIVATE, response=response, body={"code": code, "type": kind, "param": param}
    )
    assert failure_category(error) == expected


def test_transport_and_local_errors():
    request = httpx2.Request("POST", "https://provider.invalid")
    assert failure_category(openai.APITimeoutError(request)) == "timeout"
    assert failure_category(openai.APIConnectionError(request=request)) == "connection"
    assert failure_category(ValueError(PRIVATE)) == "response_validation"
    assert failure_category(RuntimeError(PRIVATE)) == "unexpected"


def test_sdk_failure_logs_only_fixed_category(monkeypatch, caplog):
    thread, _ = analysis.example()
    monkeypatch.setenv("OPENAI_API_KEY", PRIVATE)
    calls = []

    def reject(request):
        body = json.loads(request.content)
        calls.append((request.url.path, body["store"], body["text"]["format"]["strict"]))
        return httpx2.Response(
            429,
            headers={"x-request-id": PRIVATE},
            json={
                "error": {
                    "code": "project_spend_limit_exceeded",
                    "type": "insufficient_quota",
                    "message": PRIVATE,
                    "param": PRIVATE,
                }
            },
        )

    with openai.OpenAI(
        api_key=PRIVATE,
        base_url="https://provider.invalid/v1",
        max_retries=0,
        http_client=httpx2.Client(transport=httpx2.MockTransport(reject), trust_env=False),
    ) as client:
        monkeypatch.setattr(analysis, "OpenAI", lambda **kwargs: client)
        result = service.exchange({"op": "analyse", "consent": True, "thread": thread.model_dump()})

    assert calls == [("/v1/responses", False, True)]
    assert caplog.messages == ["AI analysis failed [project_spend_limit]"]
    assert caplog.records[0].exc_info is None
    assert set(result) == {"error"} and "project_spend_limit" not in result["error"]
    for value in (PRIVATE, thread.subject, thread.messages[0].body):
        assert value not in str(result) + caplog.text
