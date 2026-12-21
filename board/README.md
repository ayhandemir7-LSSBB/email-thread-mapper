# Project board

[Home](../README.md) · [Engineering guide](../AGENTS.md) · [Quality results](../docs/quality.md) · [Delivery cards](../project_structure.md)

**21 December 2026 · Invited pilot.** The [live AI check](../docs/quality.md#live-ai-check) returned a cited brief after credits were restored. [All 135 automated tests passed](../docs/quality.md#automated-checks). See the [numbered PDF result](../docs/quality.md#numbered-pdf-check) and [Cedar Depot walkthrough](../demo/README.md).

## Before picking up work

Read the decision log below. Check the latest commits, open pull requests and [Render service](https://dashboard.render.com/web/srv-dck3ns8m7kps73bvp1og) for newer facts. Pick a card, identify the affected scope and record evidence in the change. Use pull requests to keep this board current. The board records prior decisions. It cannot grant permission for new spending, disclosure or merges.

| State | Card and owner role | Next action | Evidence to close |
| --- | --- | --- | --- |
| Backlog · First feature request | [FR-001 · Decision dependencies](FR-001-decision-dependencies.md) | Show the email timeline, forks, prerequisites, owners and what can proceed in parallel on one map. Investigate the reported single AI branch. | [Issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14) · Verify the first actionable decisions, cross-branch links and changes after reopening. |
| Ready | Q1 · Engineering | Investigate extra splits in Harbour and Cedar without headings. Review M22 and M23. | Compare both v1 score reports. Explain each gain or loss. Keep unknown owners unknown. |
| Ready | Q2 · Independent reviewer | Draft unseen fictional conversations with forwarded and nested replies. Freeze the answer key before running the mapper. | New versioned cases, first-pass scores and a record of what was held out |
| Ready | UX1 · Pilot lead | Try a physical iPhone in Safari with larger text, portrait and landscape, rotation and VoiceOver. | Device, OS, checks and issues, using fictional content |
| Ready | P1 · Product owner | Observe an invited reviewer on one sample. Ask for the blocking decision and the email proving it. | Anonymised timing and corrections in the [pilot scorecard](../gtm/README.md) |
| Verified | A1 · Workspace owner | Review shared access and usage limits before expanding the pilot. | [Main St](../docs/quality.md#live-ai-check) returned all eight messages and 12 verified excerpts. |
| Ready | Q4 · Pilot reviewer | Rate unseen open actions before viewing the AI matrix. | Compare first action, urgency band, deadline interpretation and cost evidence with the [priority checks](../docs/quality.md#priority-checks). |
| Ready | Q3 · Engineering | Investigate why Main St omitted a permit action and returned Waiting for the main track. Check incomplete closing lists on further exports. | Measure actions, owners and dependencies separately. Retain the first-pass results. |
| Needs review | D1 · Privacy and deployment leads | Evaluate actual data use, roles, contracts, retention and locations before a client pilot. | [GDPR checklist](../gdpr/README.md) and [AI review](../eu-ai-act/README.md) with scope, date and accountable reviewer |
| Later | F1 · Product owner | Evaluate OCR, MSG, exports and inbox requests against user evidence. | A separate scoped decision before adding integrations or persistence |

## Decision and approval log

Dates use Berlin time. Owner means the project owner. Entries marked implemented describe engineering choices within the requested work. They do not imply a separate legal or budget approval.

| ID and date | Decision | Authority and evidence |
| --- | --- | --- |
| D01 · 20 Dec | Merge the local MVP with PDF, EML and pasted text. Retain the source timeline and original pitch. | Owner requested the merge. [PR 1](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/1) |
| D02 · 20 Dec | Deploy main on Render Free in **AI consulting and Integration**. Keep the public demo fictional and protect private intake. | Owner selected workspace and approved deployment. [PR 2](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/2) and [PR 3](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/3) |
| D03 · 21 Dec | Move the existing service into **My project → Production**. Keep its URL and automatic application deploys. Blueprint sync stays manual. | Owner approved the [specific move plan](https://dashboard.render.com/blueprint/exs-dck7mfgm7kps73cbsh6g/sync/exe-dck7migm7kps73cbsplg). [PR 4](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/4) |
| D04 · 21 Dec | Accept any username or none. Check the workspace password alone. Individual invitation codes remain available. | Owner requested. [PR 5](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/5) |
| D05 · 21 Dec | Show forks on phones, animate processing milestones, add three downloadable long threads and compare against expected outcomes. | Owner requested delivery and merge. [PR 6](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/6) · [Live release evidence](../docs/quality.md#release-check) |
| D06 · 21 Dec | Implement quick maps in the browser after the server preview. Optional AI stays behind a separate permission step. No n8n workflow is needed for this path. | Implemented in PR 6. n8n was optional. API setup instructions were requested, with no paid benchmark authorised. |
| D07 · 21 Dec | Organise documentation, add screenshots, quality history and this board. Track ROI as an assumption until measured. | Owner requested repository improvements. This board is maintained in Git. |
| D08 · 21 Dec | Add both [Cedar Depot videos](../demo/README.md), matching captions, scripts and the separate Sarah narration. Keep the original pitch. | Owner approved a media and documentation merge after checks. The owner will send the invitation. No external message or repository access grant is included. |
| D09 · 21 Dec | Verify the existing Render deployment after the owner configured OpenAI. | Owner authorised one fictional Main St analysis. [Results](../docs/quality.md#live-ai-check) distinguish configuration, preview and provider response. This did not authorise a paid benchmark. |
| D10 · 21 Dec | Add a server-side category for failed analysis. Keep the existing browser response and avoid recording content or exception details. | Owner approved a tested diagnostic merge, deployment and one further fictional test for A1. No model, key or billing changes. [Coverage](../docs/quality.md#diagnostic-coverage) |
| D11 · 21 Dec | Record the [PR 9](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/9) test results and the confirmed credit issue. A1 stays open until a successful live check. | Owner approved a documentation commit and merge after checks. No new provider request or billing change. |
| D12 · 21 Dec | Close A1 after the [successful follow-up](../docs/quality.md#live-ai-check). Improve numbered PDF intake and quick maps, then check the [29-message export](../docs/quality.md#numbered-pdf-check). | Owner approved fixes, regression tests, documentation, merge and deploy after checks, plus one AI analysis of the fictional export after preview verification. The supplied PDF stays outside Git. |
| D13 · 21 Dec | M2 · Require a timeline assignment for each email and resolve citations from numbered passages for long AI analyses. Preserve source checks after the [first long analysis failed validation](../docs/quality.md#long-thread-ai-checks). | Owner approved a separate fix, merge after checks and one more paid test on the same fictional PDF. Record only aggregate results in the pull request. No additional runs, model or billing changes. |
| D14 · 21 Dec | M3 and M4 · Add a [priority matrix](../docs/evaluation.md#priority-matrix) with 30% impact, 25% deadline, 25% dependencies and 20% delay risk. Keep effort separate from cost. | Owner requested implementation, testing, commit and deployment. Use the existing analysis request. Neutral missing values, provisional labels and band thresholds are implementation choices. [Verification](../docs/quality.md#priority-checks) |
| D15 · 21 Dec | [FR-001](FR-001-decision-dependencies.md) · Record the owner's first feature request for a future session. A reviewer needs to see which decisions release other branches. | Request recorded in [issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14). Implementation deferred. The reported one-branch result still needs reproduction. |

## Updating the board

Use the next free ID. Keep old decisions visible. Link the entry that a later decision replaces. Do not copy private messages or credentials. Record the scope of the actual approval and its evidence. For an unresolved question, use **Owner decision** or **Needs review**.

| Date | Card | State | Scope and exclusions | Decision maker | Evidence or open question | Next check |
| --- | --- | --- | --- | --- | --- | --- |
| YYYY-MM-DD | ID | Proposed | What would change | Role | PR or review link | Event or date |

At handoff, record tests run, untested paths, changed files, deployment status and the next open question. Never include a real email, token or password. Snapshot dates refer to the latest review.
