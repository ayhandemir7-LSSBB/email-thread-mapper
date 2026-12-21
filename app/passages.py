"""Constrain long-thread citations to numbered passages from the reviewed messages."""

import re
from enum import Enum
from math import ceil
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, create_model

from .intake import Thread
from .priority import Assessment

# Leave room for status, basis and decision enums within the provider's schema budget.
MAX_PASSAGES = 850
LONG_THREAD = 12


class CoverageError(ValueError):
    """The proposed timeline does not cover the supplied messages."""


class CitationError(ValueError):
    """A claim did not have a verifiable source."""


class AssignmentError(ValueError):
    """A returned assignment refers to an unknown topic."""


class MissingOutputError(ValueError):
    """The provider did not return a parsed response."""


class PlanRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Claim(PlanRecord):
    owner: str | None
    basis: Literal["Explicit", "Inferred", "Unknown"]


class Action(Claim):
    action: str
    state: Literal["Open", "Decided"]
    priority: Assessment | None = Field(default=None, exclude_if=lambda value: value is None)
    urgency: Literal["High", "Medium", "Low"] | None = None
    cost: Literal["$", "$$", "$$$"] | None = None


class Topic(Claim):
    title: str
    status: Literal["Decided", "Waiting", "Blocked", "Unknown"]
    reason: str
    gates_main: bool


def _spans(body: str) -> list[tuple[int, int]]:
    """Keep offsets so that a joined passage is still one exact source substring."""
    starts = [0]
    for boundary in re.finditer(r"\s+", body):
        pos = boundary.start()
        # A numbered list marker alone is never useful as evidence.
        end_sentence = body[pos - 1] in ".!?" and not re.fullmatch(r"\d+\.", body[starts[-1] : pos])
        if "\n" in boundary[0] or end_sentence or pos - starts[-1] >= 220:
            starts.append(boundary.end())
    return list(zip(starts, [*starts[1:], len(body)], strict=True))


def index_thread(thread: Thread) -> tuple[dict, dict[str, dict[str, str]]]:
    """Only the request-local lookup contains the mapping from keys to quotes."""
    spans = [_spans(m.body) for m in thread.messages]
    count = sum(map(len, spans))
    # Combining adjacent spans per message costs at most one rounding slot per email.
    stride = 1 if count <= MAX_PASSAGES else ceil(count / (MAX_PASSAGES - len(spans)))
    messages = []
    lookup = {}
    for message, ranges in zip(thread.messages, spans, strict=True):
        parts = {}
        for i in range(0, len(ranges), stride):
            start = ranges[i][0]
            stop = ranges[min(i + stride, len(ranges)) - 1][1]
            quote = message.body[start:stop].strip()
            key = f"{message.id}.{len(parts) + 1}"
            parts[key] = quote
            lookup[key] = {"message_id": message.id, "quote": quote}
        fields = message.model_dump(include={"id", "sender", "date"})
        messages.append({**fields, "passages": parts})
    return {"subject": thread.subject, "messages": messages}, lookup


def plan_schema(thread: Thread, keys: list[str]) -> type[BaseModel]:
    """Only generated identifiers, never correspondence, enter the JSON schema."""
    passage = Enum("Passage", {f"P{i}": key for i, key in enumerate(keys)}, type=str)
    sources = (list[passage], Field(min_length=1))
    action = create_model("CitedAction", __base__=Action, sources=sources)
    topic = create_model(
        "CitedTopic", __base__=Topic, sources=sources, decisions=(list[action], ...)
    )
    membership = Annotated[list[int], Field(min_length=1)]
    stations = create_model(
        "Timeline", __base__=PlanRecord, **{m.id: (membership, ...) for m in thread.messages}
    )
    return create_model(
        "ThreadPlan",
        __base__=PlanRecord,
        title=(str, ...),
        main=(topic, ...),
        branches=(list[topic], ...),
        assignments=(stations, ...),
    )


def unpack_plan(plan: BaseModel, lookup: dict[str, dict[str, str]]) -> dict:
    """Resolve references first, then pass the result to the normal brief validator."""
    data = plan.model_dump(mode="json")
    topics = [data["main"], *data["branches"]]
    groups = [[] for _ in topics]
    for mid, memberships in data["assignments"].items():
        for index in dict.fromkeys(memberships):
            if index < 0 or index >= len(groups):
                raise AssignmentError("Unknown topic")
            groups[index].append(mid)

    def cited(item: dict) -> dict:
        keys = item.pop("sources")
        if not keys or any(key not in lookup for key in keys):
            raise CitationError("Missing or unknown source")
        return {**item, "evidence": [lookup[key] for key in dict.fromkeys(keys)]}

    tracks, decisions = [], []
    for index, (topic, mids) in enumerate(zip(topics, groups, strict=True)):
        identifier = "Main" if index == 0 else f"T{index}"
        for action in topic.pop("decisions"):
            decisions.append({"track_id": identifier, **cited(action)})
        tracks.append({"id": identifier, "message_ids": mids, **cited(topic)})
    return {
        "title": data["title"],
        "main": tracks[0],
        "branches": tracks[1:],
        "decisions": decisions,
    }
