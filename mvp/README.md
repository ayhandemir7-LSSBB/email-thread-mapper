# MVP · A meeting brief from one email thread

[Home](../README.md) · [Project board](../board/README.md) · [Delivery cards](../project_structure.md)

A project lead inherits a long conversation before a handover meeting. They need to identify the unresolved approvals, check the evidence and decide who to contact. The pilot supports a human review of the messages the lead supplies.

## Walk through Cedar Depot

[Open the live case](https://email-thread-mapper.onrender.com/?example=cedar) · [Watch the 2:29 walkthrough](../demo/Email-Thread-Mapper-Sarah.mp4) · [Chapter guide](../demo/README.md#jump-to-a-chapter) · [Read all 24 emails](../benchmarks/v1/threads/cedar.txt) · [Expected answers](../benchmarks/v1/expected.json)

<p>
  <img src="../docs/screenshots/five-branches.png" width="300" alt="Five branches. Only drainage and night training feed the waiting line.">
</p>

The team approved a drainage basket after two tests. A clip then came loose in a third wash and the inspector withdrew acceptance. A correct brief should bring that reversal to the meeting, even though the earlier approval is real.

| Branch | Expected state | Holds up handover? | Check |
| --- | --- | --- | --- |
| Traction power | Decided | No | Keep the accepted evidence visible. |
| Drainage | Blocked | Yes | Check the witnessed heavy-wash retest with Luz Vega. |
| Crew rooms | Decided | No | Keep this separate from training. |
| Spare parts | Waiting | No | Avoid delaying the entire site for the parts question. |
| Night training | Waiting | Yes | Check the roster and identify the missing overtime approver. |

## What ships

| Step | Product behaviour | What a reviewer can verify |
| --- | --- | --- |
| Read | One text PDF, EML with quoted history, or pasted conversation | Sender, date, recovered order, warnings and page references where available |
| Map | Browser rules after preview, or opt-in provider analysis when configured | Topics, status labels, dependencies and the emails behind them |
| Review | Tap a branch, search emails, bookmark evidence and correct decisions | Original message stays unchanged. A correction updates the draft. |
| Prioritise | Use the [impact and urgency matrix](../docs/evaluation.md#priority-matrix) to inspect the first action and edit its factors | Confirm provisional scores and deadlines. Cost and effort are separate. |
| Confirm | Hold to confirm or use the confirmation dialog | Editing reopens the draft. Nothing is sent to another system. |
| Finish | Clear and sign out | A private preview requires sign-in again. There is no map history. |

## How to read the map

Solid lines split the conversation into topics. Dashed connectors identify dependencies still holding up the main issue. A waiting branch may be independent. A branch describes a topic, so it can include multiple senders and multiple decisions. Open the dated messages for exact wording and order.

The overview groups replies by topic. The original timeline keeps individual messages in order. Longer maps can wrap. The mobile check covers three to five branches, and does not guarantee every possible thread fits in one viewport.

## Outside the pilot

No inbox permissions, forwarding address, MSG import, OCR, attachment analysis, automated redaction, shared history or outbound actions. The tool cannot decide whether to sign off infrastructure, authorise spending or assign work. Review unsupported inferences with the project lead.

[Quality limits](../docs/quality.md) · [Data flow](../docs/data-handling.md) · [First pilot](../gtm/README.md)
