# FR-001 · Which decisions unlock the thread?

**Feature request 1 · Backlog · 21 December 2026**

[GitHub issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14) · [Requests](README.md) · [Board](../README.md) · [Decision D15](../decisions/README.md#d15-decision-dependencies) · [Scoring rules](../../docs/evaluation.md#priority-matrix)

**The reviewer should be able to answer three questions from one map.** How did the discussion split into topics? Who can act now? Which decisions would that unlock?

## What prompted this request

The owner ran AI analysis and saw only one side branch where they expected several lines of work. The exact input and output are unavailable for this report. Reproduce the behaviour with fictional messages before assigning a cause. A single branch can be correct for a simple thread.

At [the reporting revision](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/tree/9c964de0bc5f4a0ac342f871f141dd6da5f5a0df), a decision belongs to a track. A branch can flag that it blocks the main outcome with `gates_main`. A dependency rating contributes 25% of a priority score. Neither field identifies the individual prerequisites of a particular decision. Investigate grouping and dependency modelling separately.

## Proposed reviewer experience

| Question | What the map should show |
| --- | --- |
| What happened when? | Put dated emails in chronological order within each topic. Show where the discussion forks, rejoins or ends unresolved. A message can support more than one topic. Keep one stable message ID and flag uncertain dates. |
| What blocks this outcome? | Trace arrows from each prerequisite to what it unlocks, including across branches. Distinguish replies from dependencies. Select a blocked decision to highlight its full upstream chain. |
| What can I do now? | Mark actionable decisions, owners, priority and work that can proceed in parallel. Keep urgent blocked work visible. Use the existing priority matrix to order available work. |
| What changes if I act? | Select a prerequisite to highlight affected decisions. Identify any other conditions that must still be met. Recalculate after confirmation, correction or reopening. |
| Why should I trust this link? | Open the cited email and exact excerpt from the connection. Mark inferences and disputed links. Let a reviewer correct them. Earlier dates and shared subjects alone cannot prove a dependency. |

Keep the overall path visible on desktop and phone. Show labels as well as colour. Let the reviewer zoom into a branch, read the evidence and return to the same position. An overview should remain available even for a long thread.

## Fictional acceptance case

Launch is the highest priority. The reviewer can start with the contract and the venue clearance in parallel. The design change is optional. The following example illustrates the intended behaviour and uses invented messages.

| Email | Time | Evidence |
| --- | --- | --- |
| M1 | 09:00 | Jo owns the launch decision. This is our highest priority. |
| M2 | 09:10 | Kim must sign the contract before Lee can book delivery. |
| M3 | 09:20 | Sam can obtain venue clearance now, independently of the contract. |
| M4 | 09:30 | Ari can adjust the badge colour any time. It has no bearing on launch. |
| M5 | 09:40 | Jo can authorise launch only after Lee books delivery and Sam obtains clearance. |

```mermaid
flowchart TD
    A["Kim · Sign contract"] -->|"M2"| B["Lee · Book delivery"]
    B -->|"M5"| D["Jo · Authorise launch"]
    C["Sam · Obtain clearance"] -->|"M5"| D
    E["Ari · Badge colour · Independent"]
```

Arrows mean “required before”. Both incoming conditions for launch must hold. The graph illustrates decision order. The source timeline still begins with M1.

- [ ] At M5, show three direct prerequisites across the map. Recommend Kim and Sam as parallel starting points for launch. Keep Ari's change independent.
- [ ] After Kim signs, Lee can book delivery. Signing alone cannot release launch.
- [ ] After Lee books, show Sam's clearance as the remaining blocker. When both conditions are met, Jo can decide. Keep launch open until Jo confirms.
- [ ] If the contract is reopened, flag the affected delivery and launch path for review. Preserve the booking history and unrelated clearance.
- [ ] A genuine single-topic control should stay simple. Flag conflicting or circular requirements for review instead of inventing an order.

## Pickup guide for any coding agent

1. Read [issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14) and the [board](../README.md). Check for newer work. The request is parked for a future implementation session.
2. Start with the fictional case above and [Harbour Hall](../../examples/priority-demo.txt). Compare the input timeline, the extracted topics, the ranked decisions and the rendered map. Check AI and quick maps separately. Record the first point where a branch or link disappears.
3. Inspect the schemas in [analysis](../../app/analysis.py) and [passages](../../app/passages.py), the [quick map](../../app/web/draft.js), [ranking and corrections](../../app/web/plan.js) and [map rendering](../../app/web/flow.js). Consider stable decision IDs and evidence for each directed dependency. Preserve the existing source checks.
4. Before implementation, agree how to present uncertain dependencies and alternative routes where either approval is sufficient. Keep the example above as an explicit case requiring both.
5. Verify branch grouping, directed dependency precision and recall, first actionable decisions, source support and reordering after edits. Include a phone walkthrough and compare [both existing benchmarks](../../docs/quality.md). Record the outcome in the issue.

**Handoff scope** · Recording the request leaves the feature open. No implementation, new provider analysis or production feature release is part of this card's intake.
