"""Scoring inputs and price handling on fictional email. No live requests."""

from unittest.mock import Mock

import pytest
from openai.lib._pydantic import to_strict_json_schema
from pydantic import ValidationError

from app.analysis import Brief, example, extract, validate_sources
from app.passages import index_thread, plan_schema
from app.priority import PRIORITY_INSTRUCTIONS, Assessment, check_estimate


def estimate(**changes):
    values = dict(
        impact=4,
        deadline=4,
        dependency=3,
        risk=3,
        confidence="High",
        reason="Opening depends on a signed work order.",
        quoted_cost=None,
        effort="Small",
    )
    return Assessment(**{**values, **changes})


@pytest.mark.parametrize(
    ("quote", "selected", "accepted"),
    [
        ("The quote is EUR 2.95 per unit.", "EUR 2.95", True),
        ("Quote 1.250,00 € per visit.", "1.250,00 €", True),
        ("Please approve $50.", "$50", True),
        ("Please approve $500.", "$50", False),
        ("Please approve $5.25.", "$5", False),
        ("It takes 15 minutes.", "15", False),
        ("No price yet.", "EUR 80", False),
        ("Please approve $50.", "$$$", False),
    ],
)
def test_money_requires_the_complete_cited_amount(quote, selected, accepted):
    priority = estimate(quoted_cost=selected)
    check_estimate(priority, [quote])
    assert priority.quoted_cost == (selected if accepted else None)


def test_estimate_uses_only_this_actions_verified_quotes():
    thread, brief = example()
    thread.messages[0].body += " The cost is EUR 250."
    brief.decisions[0].priority = estimate(quoted_cost="EUR 250", deadline=None)
    result = validate_sources(thread, brief).decisions[0].priority
    assert result.quoted_cost is None
    assert result.confidence == "Medium"
    thin = estimate(impact=None, deadline=None, dependency=None)
    check_estimate(thin, [])
    assert thin.confidence == "Low"


@pytest.mark.parametrize(
    "change", [{"impact": -1}, {"deadline": 5}, {"risk": "High"}, {"score": 99}, {"effort": "Free"}]
)
def test_invalid_or_model_computed_ratings_are_rejected(change):
    with pytest.raises(ValidationError):
        estimate(**change)


def test_short_and_indexed_responses_share_the_same_assessment_contract():
    thread, _ = example()
    _, lookup = index_thread(thread)
    short = to_strict_json_schema(Brief)
    long = to_strict_json_schema(plan_schema(thread, list(lookup)))
    assert short["$defs"]["Assessment"] == long["$defs"]["Assessment"]
    for schema, name in [(short, "Decision"), (long, "CitedAction")]:
        decision = schema["$defs"][name]
        assert "priority" in decision["required"]
        assessment = schema["$defs"]["Assessment"]
        assert set(assessment["required"]) == set(assessment["properties"])
        assert "score" not in assessment["properties"]
        assert assessment["additionalProperties"] is False


def test_single_opt_in_call_cannot_override_calculation_or_add_a_price_band():
    thread, brief = example()
    brief.decisions[0].priority = estimate()
    brief.decisions[-1].priority = estimate()
    client = Mock()
    client.responses.parse.return_value.output_parsed = brief
    with pytest.raises(PermissionError):
        extract(thread, consent=False, client=client)
    actual = extract(thread, consent=True, client=client)
    client.responses.parse.assert_called_once()
    request = client.responses.parse.call_args.kwargs
    assert PRIORITY_INSTRUCTIONS in request["instructions"]
    assert request["store"] is False
    assert actual.decisions[0].priority == estimate()
    assert actual.decisions[-1].priority is None
    assert all(d.urgency is None and d.cost is None for d in actual.decisions)
