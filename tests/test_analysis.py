from unittest.mock import Mock

import pytest

from app.analysis import Brief, example, extract, validate_sources


def test_source_check_and_timeline():
    thread, brief = example()
    assert len(brief.branches) == 3
    assert {t.title for t in brief.branches if t.gates_main} == {"Utilities", "Cost split"}
    assert brief.branches[0].basis == "Inferred"
    assert brief.branches[1].basis == "Explicit"
    assert brief.decisions[0].owner == "City PM"
    brief.branches[1].message_ids.reverse()
    assert validate_sources(thread, brief).branches[1].message_ids == ["M4", "M6"]


@pytest.mark.parametrize("issue", ["missing", "invented", "wrong", "track", "gap", "duplicate"])
def test_invalid_evidence(issue):
    thread, brief = example()
    decision = brief.decisions[0]
    if issue == "missing":
        decision.evidence = []
    elif issue == "invented":
        decision.evidence[0].quote = "A permit was refused"
    elif issue == "wrong":
        decision.evidence[0].message_id = "M999"
    elif issue == "track":
        decision.track_id = "Z"
    elif issue == "duplicate":
        brief.branches[0].id = brief.main.id
    else:
        brief.main.message_ids.pop()
    with pytest.raises(ValueError):
        validate_sources(thread, brief)


def test_absent_owner_is_flagged():
    thread, brief = example()
    decision = brief.decisions[0]
    decision.owner = "An unknown party"
    decision.basis = "Explicit"
    assert validate_sources(thread, brief).decisions[0].basis == "Inferred"


def test_api_is_explicit_and_structured():
    thread, brief = example()
    client = Mock()
    with pytest.raises(PermissionError):
        extract(thread, consent=False, client=client)
    client.responses.parse.assert_not_called()
    client.responses.parse.return_value.output_parsed = brief
    assert extract(thread, consent=True, client=client) == brief
    args = client.responses.parse.call_args.kwargs
    assert args["store"] is False
    assert args["text_format"] is Brief
    assert "pages" not in args["input"]
    assert "needs a city permit" in args["input"]


def test_print_annotations_are_not_sent_to_the_provider():
    import json

    from app.intake import PrintedHeader

    thread, brief = example()
    thread.messages[0].printed = PrintedHeader(
        reference="M087", subject="Printed caption", branch="Private branch", reply_to="M060"
    )
    client = Mock()
    client.responses.parse.return_value.output_parsed = brief
    extract(thread, consent=True, client=client)
    payload = json.loads(client.responses.parse.call_args.kwargs["input"])
    assert all(set(m) == {"sender", "date", "id", "body"} for m in payload["messages"])
    assert "Private branch" not in str(payload)
