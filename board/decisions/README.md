# Decision and approval log

[Project board](../README.md) · [Feature requests](../feature-requests/README.md) · [Quality report](../../docs/quality.md) · [Engineering guide](../../AGENTS.md)

This register connects the owner's choices with the work that followed. Dates are in Berlin time. D01–D15 retain their original IDs. D16 records this documentation update. The evidence covers the original brief, all 13 merged application and documentation pull requests, [Issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14) and [PR #15](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/15).

**How to read this log**

An owner decision gives the agreed scope. Implementation notes describe choices made while building it. Each test result applies to the case and revision shown. Earlier approvals apply only to their recorded work. The [open questions](#open-questions) remain undecided.

## 20 December 2026

### D01 Scope and first user

**Owner decision** · Build a meeting brief for someone inheriting a long email thread. The original reviewer is a rail engineering director in Canada. Accept a text PDF from the first release alongside EML and pasted text. Preserve the original pitch and visuals. The owner approved the local MVP merge.

**Implementation** · Python 3.12 and Gradio run locally. Keep a chronological timeline with message IDs, PDF pages and date warnings. Link topics, owners and decisions to source excerpts. A reviewer can correct and confirm a draft. Confirmation changes the current review only. The app does not approve work, send email or connect to a mailbox.

**Pilot limits** · One conversation at a time, English headers first, up to 12 MiB, 80 PDF pages, 180,000 characters and 300 messages. Scans require a text layer. Preserve the source timeline when reviewers change an assessment.

[Original brief](../../docs/project-idea.md) · [MVP](../../mvp/README.md) · [Delivery cards](../../project_structure.md) · [PR #1](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/1)

### D02 Public demo and private workspace

**Owner decision** · Use the existing private GitHub repository and deploy from `main` to Render Free in **AI consulting and Integration**. Make the fictional demo shareable. Protect uploads, pasted text and AI analysis behind sign-in.

**Implementation** · The Frankfurt service runs Starlette. The local Gradio workflow remains available. The private preview uses a bounded parser process. The service keeps temporary sessions and preview digests in memory. It has no thread database. A restart can end sessions. Keep deployment credentials and the OpenAI key in the server environment.

[Hosting](../../docs/hosting.md) · [Data flow](../../docs/data-handling.md) · [PR #2](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/2) · [PR #3](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/3)

## 21 December 2026

### D03 Render project placement

**Owner decision** · Apply the reviewed plan for the existing service under **My project → Production**. Keep the service URL, free plan, login and automatic application deployments from `main`. The Blueprint records infrastructure settings with automatic sync off. The approved plan also cleared an unused static-site path.

**Implementation** · The same web service appears in Services and in the project. Blueprint changes receive separate review. The guided sample previews the bundled eight-message PDF and opens the hand-prepared map without a provider call.

[Reviewed plan](https://dashboard.render.com/blueprint/exs-dck7mfgm7kps73cbsh6g/sync/exe-dck7migm7kps73cbsplg) · [Blueprint](../../deploy/render.yaml) · [PR #4](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/4)

### D04 Sign-in

**Owner decision** · Accept any username, including a blank entry. Check only the password on the password form. This supersedes the original username check in D02.

**Implementation** · The name stays in the browser. Shared password access has shared usage limits. Individual invitation codes remain an alternative. Reviewers need no personal API key.

[Access guide](../../docs/hosting.md#manage-access) · [PR #5](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/5)

### D05 Mobile map and quality baseline

**Owner decision** · Fit the branching map on an iPhone. Show forks, blockers, owners and decisions. Explain progress with icons and timed steps. Create three detailed fictional conversations of more than 20 emails each, store expected outcomes and compare results over time.

**Implementation** · Flow, Decisions and Emails share a review. Loading follows actual milestones and elapsed time. The five mapping stages cover reading, drawing branches, marking blockers and decisions, linking owners to evidence, and scoring priorities. The app supports reduced motion, search, favourites, corrections, hold or tap confirmation and reset. Editing a confirmed map reopens the draft.

**Evidence** · Harbour Road, North Quay and Cedar Depot each have 24 emails. All 216 message comparisons passed across text, PDF and EML. Quick-map decision F1 reached 100% with headings and 80% without. These are development cases. A physical iPhone walkthrough remains open.

**Optional design ideas** · The owner suggested animated toggles, hold to confirm, magnetic buttons, sliding tabs, a skeleton transition, button progress, menus that open from the trigger, expanding search, motion tied to scrolling and animated favourites. These were design suggestions. Verify individual interactions before claiming coverage.

[Expected outcomes](../../benchmarks/v1/expected.json) · [Scoring method](../../docs/evaluation.md) · [Browser checks](../../scripts/check_mobile.py) · [PR #6](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/6)

### D06 Quick maps and optional AI

**Owner direction** · Let invited reviewers try their own permitted threads. The owner offered n8n if useful. The pilot works without that integration.

**Implementation** · Review the server preview first. Quick mapping then runs in the browser. OpenAI analysis requires a matching preview, configuration and explicit consent. The app sends reviewed subject, IDs, senders, dates and body text. It excludes PDF bytes, attachment files and separate printed routing metadata. The request uses `store=False`. The [implementation](../../app/analysis.py) uses the OpenAI SDK and structured output. Its current default is `gpt-6-luna`, configurable with `OPENAI_MODEL`. The original pitch proposed a different model. Check provider handling separately before any client trial. No paid benchmark was approved here.

[Data flow](../../docs/data-handling.md) · [AI setup](../../docs/hosting.md#enable-optional-ai) · [PR #6](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/6)

### D07 Repository and pilot governance

**Owner decision** · Maintain an accessible README, screenshots, quality history, project board and records of decisions and approvals. Separate product, go-to-market, ROI, GDPR and EU AI Act material so another agent can resume the work.

**Status** · The audience and commercial case are hypotheses. The ROI model uses illustrative inputs. The governance folders track questions for accountable reviewers. No legal classification, compliance sign-off, validated savings or wider launch follows from creating those documents.

**Working agreement** · Develop on a feature branch, include the card ID in commits, check the diff for private content, run the relevant checks and open a pull request. Merge within the owner's approval for that scope. Record verification and remaining limitations in the handoff.

[Engineering guide](../../AGENTS.md) · [MVP](../../mvp/README.md) · [GTM](../../gtm/README.md) · [ROI](../../roi/README.md) · [GDPR](../../gdpr/README.md) · [EU AI Act](../../eu-ai-act/README.md) · [PR #7](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/7)

### D08 Walkthrough and sharing

**Owner decision** · Produce a browser walkthrough of up to 2½ minutes, with a script, subtitles and ElevenLabs Sarah narration. Store both versions and supporting assets in the repo. The owner approved the media and documentation merge after checks and chose to send the introduction and video personally.

**Delivered** · The recommended Cedar Depot cut runs 2:29. The original cut, separate audio, timed captions and scripts remain available. The public demo link and MP4 work for the intended sharing flow. No invitation or repository access grant was authorised.

[Demo kit](../../demo/README.md) · [PR #8](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/8)

### D09 Initial provider check

**Owner decision** · After configuring the key, the owner authorised one fictional Main St analysis. The workspace offered AI and recovered all eight messages. The request returned no brief. Configuration alone could not establish provider access or a diagnosis.

[Initial check](../../docs/quality.md#initial-check-before-diagnostics) · [PR #8](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/8)

### D10 Private diagnostics

**Owner decision** · Merge tested diagnostics, deploy and repeat the fictional check once. Leave the key, model and billing settings unchanged.

**Implementation** · Log a fixed category, excluding correspondence, raw errors, credentials, headers and identifiers. Keep the browser message generic. The approved check returned `credits_exhausted`.

[Diagnostic guide](../../docs/hosting.md#diagnose-an-ai-failure) · [Category definitions](../../app/diagnostics.py) · [PR #9](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/9)

### D11 Credit issue and reporting

**Owner decision** · Commit the revised README, structure and quality notes. Merge the documentation after checks. This approval covered the 94-test snapshot and the credit issue. It included no additional model call or billing change.

**Outcome** · The owner subsequently added credits. The successful follow-up in D12 resolved the access issue. Keep this earlier incident distinct from the long-thread validation failure.

[Credit incident](../../docs/quality.md#earlier-credit-issue) · [PR #10](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/10)

### D12 Numbered PDF intake and quick maps

**Owner decision** · Fix the numbered PDF workflow, run regression tests, update documentation, merge and deploy after checks. Return the original fictional export to the owner and keep it outside Git. One hosted AI test of that export was authorised after preview verification.

**Evidence** · Main St worked after credit restoration, with 12 verified excerpts and three of four reference decisions. The new importer preserved 29 of 29 messages, dates and senders. Quick mapping used explicit labels to recover three tracks, six decisions, five open items and two handovers. The first long AI result failed validation. Its exact failing rule was unavailable.

[Numbered PDF](../../docs/quality.md#numbered-pdf-check) · [Main St](../../docs/quality.md#live-ai-check) · [PR #11](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/11)

### D13 Long-thread evidence

**Owner decision** · Approve a separate fix, tested merge and one further paid analysis of the same fictional PDF. Retain strict quote checks and keep the supplied file outside Git. No standing permission for additional paid runs follows from that test.

**Implementation** · From 12 messages, use numbered passages and require every message to be assigned to a topic. Resolve source text locally, verify every excerpt and disable automatic retries on this path. Short threads retain direct quotes. The threshold is an engineering choice.

**Evidence** · The hosted run covered all 29 messages. All 141 cited excerpts matched. The brief covered 11 of 11 closing items and matched nine owner labels. It included six additional entries, including the two handovers. Excerpt fidelity and interpretation quality are separate checks.

[Long-thread checks](../../docs/quality.md#long-thread-ai-checks) · [Passage index](../../app/passages.py) · [PR #12](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/12)

### D14 Priority matrix

**Owner decision** · Implement, test, commit and deploy an editable impact and urgency matrix. Weight business impact at 30%, deadline proximity at 25%, blocking dependencies at 25% and delay risk at 20%. Show the score, confidence, rationale and cited evidence. Separate quoted prices from estimated effort. Use the existing AI request.

**Implementation** · The browser calculates a score out of 100. Each factor runs from 0 to 4. A missing factor contributes 2 and marks the result provisional. Timing uses the conversation date. Critical starts at 85, High at 65, Medium at 40 and Low at 0. Reviewers can override urgency or edit estimates locally. The order follows the urgency band and then the score. Unresolved blockers and lower stated cost bands break ties. Missing prices stay unknown. Quick maps use text rules. These cutoffs and defaults are implementation choices.

**Evidence** · In the 12-message Harbour Hall case, the two modes ranked all three open actions in the same order. Scores differed. The hosted response included 45 matching excerpts and one supported price. Review of unseen cases remains open.

[Scoring rules](../../docs/evaluation.md#priority-matrix) · [Priority checks](../../docs/quality.md#priority-checks) · [PR #13](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/13)

### D15 Decision dependencies

**Owner request · Backlog** · Record FR-001 for later. The owner saw one branch in an AI run and wants a single map of chronological email forks, decision prerequisites, owners, priorities and the order in which work can proceed. A high-priority action may have to wait for another decision.

**Status** · The current branch flag and weighted rating do not identify a decision's individual prerequisites. The cause of the one-branch result remains unverified. The feature brief proposes a test case and acceptance checks. The feature remains open.

[Feature brief](../feature-requests/FR-001-decision-dependencies.md) · [Issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14) · [PR #15](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/15)

### D16 Organise future work

**Owner decision** · File future feature requests together, consolidate the app decisions and refresh the board. Preserve the links between each request, its evidence and its approval history.

**Implementation** · The [board](../README.md) tracks work. [Feature requests](../feature-requests/README.md) hold detailed briefs. This log preserves the decisions. The documentation change is separate from implementing FR-001. [Documentation PR #15](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/15) contains the handoff.

## Open questions

| Question | Where to continue |
| --- | --- |
| Which branches did the AI omit, and at which step? How should the map show uncertain prerequisites or alternative approvals? | [FR-001](../feature-requests/FR-001-decision-dependencies.md) |
| Do unseen conversations support the same grouping, ownership and priority quality? Does the phone experience work with larger text and VoiceOver? | [Board](../README.md) · [Evaluation](../../docs/evaluation.md) |
| Are access controls and data handling suitable for a real client trial? | [GDPR review](../../gdpr/README.md) · [AI review](../../eu-ai-act/README.md) |
| Is the tool useful enough to expand, and what are the actual time savings and costs? | [Pilot scorecard](../../gtm/README.md#pilot-scorecard) · [ROI](../../roi/README.md) |
| Do reviewers need OCR, MSG, exports, inbox connections, attachment handling or saved history? | [Later options](../../project_structure.md#later) |
