"""Score the actual parser and map. Only fictional benchmark inputs are read."""

import argparse
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from app.analysis import Brief, extract, validate_sources
from app.intake import Thread, read_thread
from scripts.thread_samples import CASES, NAMES, exports

ROOT = Path(__file__).resolve().parents[1]
LABEL = re.compile(r"^[A-Za-z][A-Za-z -]{1,39}:\s*")
DRIVER = """
const fs = require('node:fs');
const run = Function(fs.readFileSync('app/web/draft.js','utf8') + ';return draftThread')();
const threads = JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(threads.map(run)));
"""


def quick(threads: list[Thread]) -> list[Brief]:
    proc = subprocess.run(
        ["node", "-e", DRIVER],
        cwd=ROOT,
        input=json.dumps([t.model_dump() for t in threads]),
        text=True,
        capture_output=True,
        check=True,
        timeout=30,
    )
    return [
        validate_sources(t, Brief.model_validate(b))
        for t, b in zip(threads, json.loads(proc.stdout), strict=True)
    ]


def score(brief: Brief, ref: dict) -> dict:
    """One-to-one matches. A single citation cannot satisfy two annotations."""
    actual = {t.id: t for t in brief.branches}
    titles = {brief.main.id: "Main"}
    labels = {m: "Main" for m in ref["main"]}
    status = gates = owners = 0
    for target in ref["branches"]:
        group = set(target["messages"])
        labels.update(dict.fromkeys(group, target["title"]))
        candidates = [t for t in actual.values() if t.id not in titles]

        def overlap(t, group=group):
            mids = set(t.message_ids)
            return len(group & mids) / len(group | mids)

        if not candidates:
            continue
        track = max(candidates, key=overlap)
        if overlap(track) < 0.5:
            continue
        titles[track.id] = target["title"]
        status += track.status == target["status"]
        gates += track.gates_main == target["gates_main"]
        owners += track.owner == target["owner"]
    assignments = {
        m: {titles.get(t.id, t.id) for t in [brief.main, *brief.branches] if m in t.message_ids}
        for m in labels
    }
    pending = list(ref["decisions"])
    extras = []
    for d in brief.decisions:
        cites = {e.message_id for e in d.evidence}
        match = next(
            (
                x
                for x in pending
                if x["source"] in cites
                and x["topic"] == titles.get(d.track_id)
                and x["state"] == d.state
                and x["owner"] == d.owner
            ),
            None,
        )
        if match:
            pending.remove(match)
        else:
            extras.append(d.evidence[0].message_id)
    return {
        "message_topics": sum(assignments[k] == {v} for k, v in labels.items()),
        "messages": len(labels),
        "branches": len(ref["branches"]),
        "predicted_branches": len(actual),
        "branch_status": status,
        "branch_dependency": gates,
        "branch_owner": owners,
        "main_status": int(brief.main.status == ref["main_status"]),
        "correct": len(ref["decisions"]) - len(pending),
        "predicted": len(brief.decisions),
        "expected": len(ref["decisions"]),
        "missed": [x["source"] + " " + x["action"] for x in pending],
        "extra_sources": extras,
    }


def parse_score(raw: bytes, thread: Thread) -> int:
    # Independent reference, the case writer stores its records newest first.
    records = re.split(r"\n\n(?=From: )", raw.decode("ascii").strip())[::-1]
    matches = 0
    for i, record in enumerate(records):
        headers, body = record.split("\n\n", 1)
        fields = dict(line.split(": ", 1) for line in headers.splitlines())
        if i >= len(thread.messages):
            continue
        m = thread.messages[i]
        matches += (
            m.id == f"M{i + 1}"
            and m.sender == fields["From"]
            and m.date == fields["Date"]
            and thread.subject == fields["Subject"]
            and m.body.split() == body.split()
        )
    return matches


def evaluate(*, use_ai: bool = False, strip_topics: bool = False) -> dict:
    expected = json.loads((CASES / "expected.json").read_text())
    counts = {}
    threads = []
    for key in NAMES:
        blobs = exports(key)
        parses = [
            read_thread(k, blob) for k, blob in zip(("text", "eml", "pdf"), blobs, strict=True)
        ]
        counts[key] = {
            k: {"matched": parse_score(blobs[0], t), "parsed": len(t.messages)}
            for k, t in zip(("text", "eml", "pdf"), parses, strict=True)
        }
        source = parses[0].model_copy(deep=True)
        if strip_topics:
            for m in source.messages:
                m.body = LABEL.sub("", m.body)
        threads.append(source)
    maps = [extract(t, consent=True) for t in threads] if use_ai else quick(threads)
    cases = {key: score(b, expected[key]) for key, b in zip(NAMES, maps, strict=True)}
    totals = Counter()
    for entry in cases.values():
        totals.update({k: v for k, v in entry.items() if isinstance(v, int)})
    p = totals["correct"] / max(1, totals["predicted"])
    r = totals["correct"] / totals["expected"]
    return {
        "mode": "OpenAI" if use_ai else "Browser rules",
        "headings_removed": strip_topics,
        "parser": counts,
        "cases": cases,
        "totals": dict(totals),
        "decision_precision": round(p, 4),
        "decision_recall": round(r, 4),
        "decision_f1": round(2 * p * r / (p + r), 4) if p + r else 0,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--strip-topics", action="store_true", help="Remove headings for a harder test"
    )
    cli.add_argument(
        "--use-ai",
        action="store_true",
        help="Send three fictional timelines to the configured OpenAI API. Charges may apply.",
    )
    flags = cli.parse_args()
    print(json.dumps(evaluate(use_ai=flags.use_ai, strip_topics=flags.strip_topics), indent=2))
