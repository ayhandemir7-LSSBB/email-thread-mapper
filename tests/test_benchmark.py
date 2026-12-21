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
