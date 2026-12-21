# Project board

[Home](../README.md) · [Decision log](decisions/README.md) · [Feature requests](feature-requests/README.md) · [Delivery cards](../project_structure.md) · [Engineering guide](../AGENTS.md)

**21 December 2026 · Invited pilot**

The latest application release is [PR #13](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/13). It includes the priority matrix. The next requested capability is a map that shows which individual decisions unlock other decisions. It is still in the backlog.

## First feature request

### [FR-001 · Which decisions unlock the thread?](feature-requests/FR-001-decision-dependencies.md)

**Backlog** · [Issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14) · [Example map and acceptance checks](feature-requests/FR-001-decision-dependencies.md#fictional-acceptance-case) · [Request history](decisions/README.md#d15-decision-dependencies)

The owner saw one side branch after AI analysis. A reviewer needs to see each topic's email history, forks and unresolved ends on one map. They should be able to trace a blocked outcome back to the decisions they can make now, see who owns each step and identify independent work.

**Start here when the owner resumes this feature.** Reproduce the report with fictional messages. Compare the preview, extracted topics, ranking and rendered map. Check AI and quick maps separately. Record the first point where a branch or dependency disappears.

**Evidence to close** · Verify the direction of each dependency, parallel starting points, the effect of reopening a decision, source citations and the phone overview. Include a single-topic control. Keep the issue open until the feature has been verified.

## Before picking up work

Read the relevant decisions, then check the current branch, [open pull requests](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pulls), [issues](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues) and [Render service](https://dashboard.render.com/web/srv-dck3ns8m7kps73bvp1og) for newer facts. Prior approvals cover only the work recorded. The [agent handoff](feature-requests/README.md#resume-with-any-coding-agent) works across coding tools.

| State | Card and owner role | Next action | Evidence to close |
| --- | --- | --- | --- |
| Ready | Q1 · Engineering | Investigate extra splits in Harbour and Cedar without headings. Review M22 and M23 alongside the FR-001 report of too few branches. | Compare both v1 reports and explain each gain or loss. Keep unknown owners unknown. |
| Ready | Q2 · Independent reviewer | Draft unseen fictional conversations with forwarded and nested replies. Freeze the answer key before analysis. | Versioned cases, first-pass scores and a record of what was held out |
| Ready | Q3 · Engineering | Investigate the omitted Main St permit, its Waiting status and the two owner differences in the 29-message test. Include incomplete recaps. | Report actions, owners, handovers and dependencies separately. Preserve the first results. |
| Ready | Q4 · Pilot reviewer | Rate unseen actions before viewing the AI matrix. | Compare first action, urgency band, deadline interpretation and cost evidence against the [rubric](../docs/evaluation.md#priority-matrix). |
| Ready | UX1 · Pilot lead | Try a physical iPhone in Safari with larger text, rotation, portrait and landscape, and VoiceOver. | Device, OS and findings using fictional content |
| Ready | P1 · Product owner | Observe an invited reviewer on one sample. Ask which decision is blocking work and which email proves it. | Anonymised timing and corrections in the [pilot scorecard](../gtm/README.md#pilot-scorecard) |
| Needs review | D1 · Privacy and deployment leads | Evaluate actual data use, roles, contracts, retention and locations before a client pilot. | Dated [GDPR checklist](../gdpr/README.md) and [AI review](../eu-ai-act/README.md) with an accountable reviewer |
| Later | F1 · Product owner | Evaluate OCR, MSG, exports and inbox requests against user evidence. | A separate scoped decision before adding integrations or persistence |

## Decision and approval log

The [complete record from D01 to D16](decisions/README.md) separates owner choices, implementation details, scoped approvals and test evidence. Dates use Berlin time.

| Find a decision | Open the record |
| --- | --- |
| Product scope, deployment and login | [D01 MVP](decisions/README.md#d01-scope-and-first-user) · [D02 Hosting](decisions/README.md#d02-public-demo-and-private-workspace) · [D03 Render project](decisions/README.md#d03-render-project-placement) · [D04 Sign-in](decisions/README.md#d04-sign-in) |
| Phone experience, quick maps and optional AI | [D05 Mobile and benchmarks](decisions/README.md#d05-mobile-map-and-quality-baseline) · [D06 AI consent and n8n](decisions/README.md#d06-quick-maps-and-optional-ai) |
| Repository, governance and sharing | [D07 Pilot handbook](decisions/README.md#d07-repository-and-pilot-governance) · [D08 Walkthrough](decisions/README.md#d08-walkthrough-and-sharing) |
| Provider access and recovery | [D09 Initial check](decisions/README.md#d09-initial-provider-check) · [D10 Diagnostics](decisions/README.md#d10-private-diagnostics) · [D11 Credit issue](decisions/README.md#d11-credit-issue-and-reporting) |
| PDF handling, citations and ranking | [D12 Numbered PDFs](decisions/README.md#d12-numbered-pdf-intake-and-quick-maps) · [D13 Long threads](decisions/README.md#d13-long-thread-evidence) · [D14 Priority matrix](decisions/README.md#d14-priority-matrix) |
| Future work | [D15 Decision dependencies](decisions/README.md#d15-decision-dependencies) · [D16 Board structure](decisions/README.md#d16-organise-future-work) · [Open questions](decisions/README.md#open-questions) |

## Verified milestones

| Work | What the evidence supports |
| --- | --- |
| A1 · Provider access restored | The eight-message [Main St check](../docs/quality.md#live-ai-check) returned 12 matching excerpts after credits were added. Review shared access and usage limits before expanding the pilot. |
| Mobile and quick maps | [Three 24-message cases](../docs/quality.md#decision-quality) scored 100% decision F1 with headings and 80% without. Device testing is still on UX1. |
| Numbered PDFs and long AI analysis | [29 of 29 messages recovered](../docs/quality.md#numbered-pdf-check). The [AI check](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/12) found all 11 closing items and matched nine owner labels. |
| Priority matrix | [Harbour Hall](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/13) ranked three actions in the same order in both modes. The scores differed. [135 offline tests](../docs/quality.md#automated-checks) passed for that release. |

## Updating the board

1. Add the next available D number to the [decision log](decisions/README.md) with date, scope, decision maker, evidence and any exclusions. Link superseded decisions and preserve the original entries.
2. Place new feature briefs in [feature requests](feature-requests/README.md). Link each issue, brief and acceptance case. Recording an idea leaves it in the backlog.
3. At handoff, update the affected card with tests, untested paths, changed files, deployment status and the next open question. Keep private uploads, credentials and correspondence outside Git.
