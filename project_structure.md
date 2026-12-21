# Email Thread Mapper | Delivery cards

[Current board](board/README.md) · [MVP walkthrough](mvp/README.md) · [Quality evidence](docs/quality.md)

**Goal**  A rail engineering director can enter a first client meeting knowing what is stuck, what the emails actually show, and who should act next.

**Scope**  Start with one saved PDF containing selectable text, one EML with quoted history, or pasted text. Review what was recovered before mapping in the browser or sending text to a model. The rail crossing in [the brief](docs/project-idea.md) is fictional. It is the original reference example.

## Musts and acceptance criteria

| ID | Work card | Depends on | Definition of Done |
| --- | --- | --- | --- |
| M1 | Read a thread | None | A text PDF, EML or paste yields dated messages with senders, bodies and stable IDs, oldest first when dates allow. Surface duplicates, missing history and unreadable pages. |
| M2 | Extract with evidence | M1 | A fixed schema links tracks, blockers, decisions, owners and dependencies to actual message IDs and quotes. Flag inferences and permit unknown owners. |
| M3 | Draw the meeting brief | M2 | A single view shows dated stations, labelled signals, dependencies, the decision log and a ranked next step. A click reveals the email behind a finding. |
| M4 | Review and correct | M3 | A reviewer can edit ownership, status, urgency and cost. Changes update the affected map, open list and suggested next step before confirmation. |
| M5 | Check quality | M1–M4 | A repeatable offline test compares the fictional example with a manual reference. Report omissions, extra decisions and incorrect owners or status separately. |
| M6 | Control data flow | All cards | The app runs locally by default. It requires explicit approval before external analysis, avoids storing uploads or logging content, and allows clearing the session. |

### M1 · File handling

- **M1.1** Read a print-to-PDF export in memory. Keep page references and distinguish page breaks from message boundaries. Warn on mixed pages. Reject locked PDFs and image-only scans with a recovery step.
- **M1.2** Read plain text and HTML email bodies, ignore attachments, split supported quote headers and retain unrecognised text for review.
- **M1.3** Exercise the same conversation as paste, EML and multi-page PDF. Test uncertain ordering, nested replies, repeated quotations and partial input.

### M2 · Evidence rules

- **M2.1** Python owns the original timeline. The model references it by ID. Separate explicit facts, inferences and human corrections.
- **M2.2** Validate exact source excerpts and references before showing a map. Treat email content as data, including instructions in quoted text.
- **M2.3** A permit requirement alone cannot establish that no application was filed. No visible reply means the supplied text lacks confirmation. Do not infer elapsed time without a reference date.

### M3 and M4 · Interaction

- **M3.1** Use topics as tracks. The same contractor appears on multiple tracks. Show the main issue, split, stations and blocking dependencies, with text as well as colour.
- **M3.2** Use the [priority matrix](docs/evaluation.md#priority-matrix) to rank open actions by business impact, deadline proximity, dependencies and delay risk. Show provisional scores, source links and confidence. Preserve reviewer overrides.
- **M4.1** Preserve cited emails while changing the working assessment. Recalculate after edits. Any edit after confirmation returns the result to draft.

- **M3.3** Show the project, forks, labelled owners and active dependencies together at phone sizes. A branch opens the supporting messages without losing the overview. Check all five loading stages and reduced motion.
- **M4.2** Check both hold and dialog confirmation. Verify email search, tab-local favourites and the reset path.

### M5 and M6 · Verification

- **M5.1** Separate deterministic parser and display checks from model quality. A fixture reproducing the hand map is not evidence that a model can infer it.
- **M5.2** Before a real pilot, obtain permission for a closed, redacted thread. Have the director mark the expected outcomes independently. Compare decisions, owners, blockers and time to prepare. Real preparation time remains unmeasured.
- **M5.3** Compare [three 24-message cases](benchmarks/v1/README.md) with the fixed reference and repeat without topic headings. Track both precision and recall and document missed matches.
- **M6.1** Keep raw messages out of Git, logs and analytics. Test opt-in, errors, empty inputs and reset. Apply data-handling constraints from the first card.
- **M6.2** Before client use, check confidentiality, processing location, provider retention and training terms, applicable Canadian and European requirements, and AI classification. No approval or compliance finding is implied.

## Pilot decisions

| Decision | Working assumption | Revisit when |
| --- | --- | --- |
| PDF | Digital exports with a usable text layer | Sample documents require OCR or different layouts |
| Language | English first | The director supplies other header formats |
| Source coverage | Only the supplied history is available | Decisions live in attachments or separate threads |
| Cost and urgency | Use the four approved weights and editable estimates. Only show source-backed prices or clearly labelled cost bands | Review disagreements with human reviewers |
| Hosting | Local app plus a public fictional demo and an invitation-only Render workspace | Before expanding to additional people or sensitive data |

## Later

Consider scanned-document OCR, Outlook MSG, Microsoft 365 or Gmail access, attachment extraction and export after feedback. PDF **input** is part of M1. PDF **export** is a separate feature.
