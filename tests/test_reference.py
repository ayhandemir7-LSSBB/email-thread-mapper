"""Offline rubric from sections 5 and 6 of docs/project-idea.md.

Match the fictional decisions by evidence, not by exact generated prose.
No real customer threads or model calls. Changed fixtures prove the checks fail
for real differences. The model's ability to recover this map remains unmeasured.
"""

from collections import Counter

from app.analysis import Brief, example

# Each key identifies the main request or approval in the sample conversation.
DECISIONS = {
    "M2": ("Open", "City PM"),
    "M5": ("Open", "City PM"),
    "M6": ("Decided", "Operator"),
    "M7": ("Open", "City finance"),
}
TOPICS = {
    ("M3", "M5"): ("Blocked", True, "City PM"),
    ("M4", "M6"): ("Decided", False, "Operator"),
    ("M7", "M8"): ("Waiting", True, "City finance"),
}


def compare(brief: Brief) -> dict[str, int]:
    """Count discrepancies without including raw message text in the report."""
    report = Counter()
    expected = DECISIONS.copy()
    for d in brief.decisions:
        references = {e.message_id for e in d.evidence}
        matches = expected.keys() & references
        if len(matches) != 1:
            report["extra_decisions"] += 1
            continue
        state, owner = expected.pop(matches.pop())
        if state != d.state:
            report["wrong_decision_status"] += 1
        if owner != d.owner:
            report["wrong_decision_owner"] += 1
    if expected:
        report["missing_decisions"] = len(expected)
    topics = TOPICS.copy()
    for track in brief.branches:
        ref = topics.pop(tuple(track.message_ids), None)
        if ref is None:
            report["unexpected_tracks"] += 1
            continue
        if ref[0] != track.status:
            report["wrong_signal"] += 1
        if ref[1] != track.gates_main:
            report["wrong_dependency"] += 1
        if ref[2] != track.owner:
            report["wrong_track_owner"] += 1
    if topics:
        report["missing_tracks"] = len(topics)
    if brief.main.status != "Blocked" or brief.main.message_ids != ["M1", "M2"]:
        report["wrong_main_line"] += 1
    return dict(report)


def test_reference():
    _, brief = example()
    assert compare(brief) == {}


def test_missing_extra_and_misattributed():
    _, brief = example()
    brief.decisions.pop()
    brief.decisions.append(brief.decisions[0].model_copy())
    brief.decisions[0].owner = "Operator"
    brief.decisions[1].state = "Decided"
    brief.branches[0].gates_main = False
    brief.branches[1].status = "Waiting"
    assert compare(brief) == {
        "missing_decisions": 1,
        "extra_decisions": 1,
        "wrong_decision_owner": 1,
        "wrong_decision_status": 1,
        "wrong_dependency": 1,
        "wrong_signal": 1,
    }
