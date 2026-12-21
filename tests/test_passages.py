"""Offline long-thread tests with a separate fictional history and a mock API."""

import json
from unittest.mock import Mock

import httpx2
import openai
import pytest
from pydantic import ValidationError

from app.analysis import extract, validate_sources
from app.diagnostics import failure_category
from app.intake import PrintedHeader, read_thread
from app.passages import (
    LONG_THREAD,
    MAX_PASSAGES,
    AssignmentError,
    CitationError,
    CoverageError,
    MissingOutputError,
    index_thread,
    plan_schema,
)


def history(count=LONG_THREAD):
    raw = "\n\n".join(
        f"From: Jo Lane\nDate: 3 Mar 2026\nSubject: Workshop\n\n"
        f"Take {i}.\nThe board is ready. Please confirm the paint."
        for i in range(1, count + 1)
    )
    thread = read_thread("text", raw.encode())
    thread.messages[0].printed = PrintedHeader(
        reference="M087", subject="Private caption", branch="Private branch", reply_to="M060"
    )
    return thread


def proposal(thread):
    main = {
        "title": "Workshop",
        "status": "Waiting",
        "reason": "Awaiting confirmation.",
        "owner": None,
        "basis": "Inferred",
        "gates_main": False,
        "sources": ["M1.2"],
        "decisions": [],
    }
    decision = {
        "action": "Confirm the paint",
        "state": "Open",
        "owner": "Jo Lane",
        "basis": "Explicit",
        "cost": None,
        "urgency": None,
        "priority": {
            "impact": 2,
            "deadline": None,
            "dependency": 2,
            "risk": 1,
            "reason": "A confirmation is outstanding. No deadline is stated.",
            "confidence": "Medium",
            "effort": "Small",
            "quoted_cost": None,
        },
        "sources": ["M2.3"],
    }
    return {
        "title": "Workshop",
        "main": main,
        "branches": [{**main, "title": "Paint", "sources": ["M2.2"], "decisions": [decision]}],
        "assignments": {m.id: [0, 1] if m.id == "M2" else [0] for m in thread.messages},
    }


def test_real_sdk_resolves_only_selected_sources_and_all_message_ids():
    thread = history(29)
    calls = []

    def respond(request):
        body = json.loads(request.content)
        calls.append(request.url.path)
        assert not body["store"] and body["text"]["format"]["strict"]
        schema = body["text"]["format"]["schema"]
        assert set(schema["$defs"]["Timeline"]["required"]) == {m.id for m in thread.messages}
        assert "priority" in schema["$defs"]["CitedAction"]["required"]
        assert "dependency" in schema["$defs"]["Assessment"]["required"]
        assert "Jo Lane" not in json.dumps(schema)
        assert "Private branch" not in request.content.decode()
        assert "Private caption" not in request.content.decode()
        payload = json.loads(body["input"])
        for src, msg in zip(thread.messages, payload["messages"], strict=True):
            assert set(msg) == {"sender", "date", "id", "passages"}
            assert " ".join(src.body.split()) == " ".join(msg["passages"].values())
        return httpx2.Response(
            200,
            json={
                "id": "resp_offline",
                "object": "response",
                "status": "completed",
                "created_at": 0,
                "model": "offline",
                "output": [
                    {
                        "id": "msg_offline",
                        "type": "message",
                        "role": "assistant",
                        "status": "completed",
                        "content": [
                            {
                                "type": "output_text",
                                "annotations": [],
                                "text": json.dumps(proposal(thread)),
                            }
                        ],
                    }
                ],
            },
        )

    with openai.OpenAI(
        api_key="synthetic-only",
        base_url="https://provider.invalid/v1",
        max_retries=0,
        http_client=httpx2.Client(transport=httpx2.MockTransport(respond), trust_env=False),
    ) as client:
        brief = extract(thread, consent=True, client=client)
    assert calls == ["/v1/responses"]
    assert brief.main.message_ids == [m.id for m in thread.messages]
    assert brief.branches[0].message_ids == ["M2"]
    assert brief.decisions[0].track_id == brief.branches[0].id
    assert brief.decisions[0].priority.effort == "Small"
    ref = brief.decisions[0].evidence[0]
    assert (ref.message_id, ref.quote) == ("M2", "Please confirm the paint.")
    ref.quote = "Invented after selection"
    with pytest.raises(CitationError):
        validate_sources(thread, brief)


@pytest.mark.parametrize("problem", ["invented", "empty", "missing", "no_topic"])
def test_schema_refuses_invalid_or_incomplete_sources(problem):
    thread = history()
    _, lookup = index_thread(thread)
    schema = plan_schema(thread, list(lookup))
    result = proposal(thread)
    if problem == "missing":
        del result["assignments"]["M2"]
    elif problem == "no_topic":
        result["assignments"]["M2"] = []
    else:
        result["branches"][0]["decisions"][0]["sources"] = (
            ["M800.3"] if problem == "invented" else []
        )
    with pytest.raises(ValidationError):
        schema.model_validate(result)


@pytest.mark.parametrize("index", [-1, 2])
def test_invalid_topic_index_fails_closed(index):
    thread = history()
    _, lookup = index_thread(thread)
    result = proposal(thread)
    result["assignments"]["M2"] = [index]
    client = Mock()
    client.responses.parse.return_value.output_parsed = plan_schema(
        thread, list(lookup)
    ).model_validate(result)
    with pytest.raises(AssignmentError):
        extract(thread, consent=True, client=client)
    client.responses.parse.assert_called_once()


def test_large_index_bounds_and_preserves_every_original_word():
    thread = history(300)
    for m in thread.messages:
        m.body += "\n" + "Café.\n" * 24 + "End."
    payload, lookup = index_thread(thread)
    assert len(lookup) <= MAX_PASSAGES
    for m, record in zip(thread.messages, payload["messages"], strict=True):
        assert " ".join(m.body.split()) == " ".join(" ".join(record["passages"].values()).split())
        for key, passage in record["passages"].items():
            assert passage in m.body and lookup[key]["message_id"] == m.id


def test_numbered_decisions_stay_with_their_list_markers():
    thread = history()
    thread.messages[
        -1
    ].body = "Final decisions\n1. Keep the date. 2. Book room 3.\n10. Order paint."
    payload, _ = index_thread(thread)
    assert list(payload["messages"][-1]["passages"].values()) == [
        "Final decisions",
        "1. Keep the date.",
        "2. Book room 3.",
        "10. Order paint.",
    ]


def test_one_long_analysis_attempt_and_no_implicit_retry(monkeypatch):
    client = Mock()
    client.return_value.responses.parse.return_value.output_parsed = None
    monkeypatch.setattr("app.analysis.OpenAI", client)
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-only")
    with pytest.raises(MissingOutputError):
        extract(history(), consent=True)
    client.assert_called_once_with(timeout=90, max_retries=0)
    client.return_value.responses.parse.assert_called_once()


def test_separate_fixed_failure_labels():
    for error, label in [
        (CoverageError, "timeline_coverage"),
        (AssignmentError, "unknown_topic"),
        (CitationError, "source_mismatch"),
        (MissingOutputError, "missing_output"),
    ]:
        assert failure_category(error("Private content")) == label
