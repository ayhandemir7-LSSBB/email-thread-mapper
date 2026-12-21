"""Evidence-based inputs to the in-browser priority matrix."""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict

Level = Literal[0, 1, 2, 3, 4]
Confidence = Literal["Low", "Medium", "High"]


class Assessment(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    impact: Level | None
    deadline: Level | None
    dependency: Level | None
    risk: Level | None
    reason: str
    confidence: Confidence
    effort: Literal["Small", "Medium", "Large"] | None
    quoted_cost: str | None


# Require a complete currency amount. A date, a unit count or part of a larger
# amount in a quote cannot establish a monetary cost.
_CURRENCY = r"(?:[$€£¥]|(?:EUR|USD|GBP|CAD|AUD|CHF|JPY|INR))"
_AMOUNT = r"\d+(?:[.,\u00a0 ]\d+)*"
_MONEY = re.compile(
    rf"(?<![\w$€£¥])(?:{_CURRENCY}\s*{_AMOUNT}|{_AMOUNT}\s*{_CURRENCY})(?!\w)",
    re.IGNORECASE,
)


def check_estimate(assessment: Assessment, quotes: list[str]) -> None:
    """Drop ungrounded money and cap confidence for thin evidence."""
    price = assessment.quoted_cost
    if price and not any(price == m[0] for quote in quotes for m in _MONEY.finditer(quote)):
        assessment.quoted_cost = None
    known = sum(
        v is not None
        for v in (assessment.impact, assessment.deadline, assessment.dependency, assessment.risk)
    )
    if known < 2 or not assessment.reason:
        assessment.confidence = "Low"
    elif known < 4 and assessment.confidence == "High":
        assessment.confidence = "Medium"


PRIORITY_INSTRUCTIONS = """For EVERY open action return a priority assessment. Use null
for priority on closed actions. Judge the specific action, not the whole branch.
Assess four independent factors on a 0 to 4 scale. Null means no evidence. Use 0
only for an explicit absence of pressure. Infer from context even if the word
urgent is never used. Do not output an overall score. Leave urgency and cost null.
- impact: 1 minor convenience, 2 team deliverable, 3 substantial customer or
  operational effect, 4 critical service, compliance or business outcome.
- deadline: use the last reliable email date in this conversation as the reference,
  never today's date. 4 due now, overdue or within 2 days, 3 within 3-7 days,
  2 within 8-14, 1 later, 0 explicitly flexible. Use null if timing is unclear.
- dependency: 1 independent follow-up, 2 affects one task, 3 holds up a workstream,
  4 required before the main release, launch or decision.
- risk: consequences of delay, from 1 reversible inconvenience to 4 severe loss,
  major disruption or missed non-recoverable window. Distinguish impact from delay.
Give one short plain-English reason for the strongest signals and any uncertainty.
Cite the passages supporting the priority, timing and cost with the action itself.
Use High confidence only for directly supported assessments, Medium for reasonable
inferences, Low for weak evidence. Keep effort null unless the described work supports
Small (one short task), Medium (several steps) or Large (substantial coordinated work).
For quoted_cost copy only an exact amount with its currency, e.g. EUR 120, for this
action from a cited passage. Preserve price units in the reason. Exclude savings,
revenue, budgets and other actions' prices. Use null if uncertain.
"""
