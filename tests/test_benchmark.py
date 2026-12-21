"""Only synthetic case files. No API credentials, network calls or expected answers in the UI."""

import json
from pathlib import Path

import pytest

from app.intake import read_thread
from scripts.evaluate import CASES, evaluate, quick, score
from scripts.thread_samples import NAMES, exports


@pytest.mark.parametrize("slug", list(NAMES))
def test_reference_covers_each_message_once(slug):
    ref = json.loads((CASES / "expected.json").read_text())[slug]
    ids = ref["main"] + [mid for t in ref["branches"] for mid in t["messages"]]
    assert len(set(ids)) == len(ids) == 24
    assert set(ids) == {f"M{n}" for n in range(1, 25)}
    for d in ref["decisions"]:
        track = next(t for t in ref["branches"] if t["title"] == d["topic"])
        assert d["source"] in track["messages"]
    assert len(exports(slug)) == 3


@pytest.mark.parametrize(("stripped", "file"), [(False, "current.json"), (True, "unlabelled.json")])
def test_scores_reproduce(stripped, file):
    result = evaluate(strip_topics=stripped)
    assert result == json.loads((CASES / file).read_text())
    for case in result["parser"].values():
        assert all(m == {"parsed": 24, "matched": 24} for m in case.values())


def test_wrong_owner_and_duplicate_change_the_score():
    ref = json.loads((CASES / "expected.json").read_text())["harbour"]
    brief = quick([read_thread("text", exports("harbour")[0])])[0]
    brief.decisions.append(brief.decisions[-1].model_copy(deep=True))
    brief.decisions[0].owner = "Unexpected signer"
    result = score(brief, ref)
    assert result["correct"] == 2 and len(result["missed"]) == 1
    assert len(result["extra_sources"]) == 2


def test_unseen_text_and_negative_claims():
    t = read_thread(
        "text",
        b"From: Jo\nDate: Jan 3\n\nI do not approve the artwork. Who can authorise the printing?",
    )
    brief = quick([t])[0]
    assert len(brief.decisions) == 1
    d = brief.decisions[0]
    assert d.state == "Open" and d.owner is None
    assert not brief.branches
    assert d.evidence[0].quote == "Who can authorise the printing?"


def test_runtime_has_no_answer_key():
    js = Path("app/web/draft.js").read_text()
    assert "expected.json" not in js and "fetch(" not in js
    assert not any(key in js.lower() for key in NAMES)


def test_closing_lists_match_owners_deadlines_and_exact_evidence():
    from app.intake import PrintedHeader

    text = (
        "From: Jules Hall <j@example.invalid>\nDate: Jan 3\nSubject: Office move\nMoving soon.\n"
        "From: Iris North\nDate: Jan 4\nCan we inspect the roof?\n"
        "From: Lee Wood\nDate: Jan 5\nThe broadband quote is ready.\n"
        "From: Jules Hall <j@example.invalid>\nDate: Jan 6\nHere is the recap.\n"
        "Decisions\n1. Book the lift (Jules)\n2. Quote for broadband approved (Lee)\n"
        "Handovers\n- Door keys from Lee to Jules\n"
        "Open items\n- Roof inspection: Iris, by 5 Feb\n"
        "- Test network: Lee and Jules\n- Find a removal van: Unassigned\nThanks"
    )
    thread = read_thread("text", text.encode())
    for i, (m, label) in enumerate(
        zip(thread.messages, ["A-main", "B-roof", "C-broadband", "A-main"], strict=True)
    ):
        m.printed = PrintedHeader(branch=label, subject=label, reference=f"M{i + 1:02}")
    brief = quick([thread])[0]
    assert brief.main.message_ids == ["M1", "M4"]
    assert [b.message_ids for b in brief.branches] == [["M2"], ["M3"]]
    assert [(d.state, d.owner) for d in brief.decisions] == [
        ("Decided", "Jules"),
        ("Decided", "Lee"),
        ("Open", "Iris"),
        ("Open", "Lee and Jules"),
        ("Open", None),
    ]
    assert brief.decisions[1].track_id == brief.branches[1].id
    assert brief.decisions[2].track_id == brief.branches[0].id
    assert brief.decisions[2].action == "Roof inspection, by 5 Feb"
    assert all(d.evidence[0].message_id == "M4" for d in brief.decisions)
    assert all(d.evidence[0].quote in thread.messages[-1].body for d in brief.decisions)


def test_later_reply_takes_precedence_over_an_old_list():
    t = read_thread(
        "text",
        b"From: Jo\nDate: Jan 3\nDecisions\n1. Sell the desk (Jo)\n"
        b"Open items\n- Key pickup: Jo\nFrom: Kim\nDate: Jan 4\n"
        b"The sale was revoked.",
    )
    b = quick([t])[0]
    assert len(b.decisions) == 1
    assert b.decisions[0].state == "Open"
    assert b.decisions[0].evidence[0].message_id == "M2"


def test_list_headings_and_routing_prose_are_not_topics_or_decisions():
    t = read_thread(
        "text",
        b"From: Jo\nDate: Jan 3\nIn reply to: River\nDecisions\n"
        b"From: Pat\nDate: Jan 4\nIn reply to: Park\nDecisions\n- Which one?",
    )
    b = quick([t])[0]
    assert not b.branches and not b.decisions
