# EU AI Act · Intended use and review

[Home](../README.md) · [MVP](../mvp/README.md) · [GDPR](../gdpr/README.md) · [Project board](../board/README.md)

**Review status · 21 December 2026.** Preliminary inventory for a human-reviewed meeting brief. No formal risk classification, conformity decision or legal approval has been made. The actual deployment, parties, intended purpose and law in force at that date all matter.

## System boundary

| Mode | How it works | Evidence or limitation |
| --- | --- | --- |
| Main St example | Authored map paired with eight fictional messages | [Source annotations](../examples/main-st.json). Demonstrates interaction only. |
| Quick map | Browser rules group messages, identify language patterns and infer owners and decisions | [Rules](../app/web/draft.js) and [synthetic scores](../docs/quality.md). Assess this mode separately under the applicable definition. |
| Optional model | The server submits reviewed message text to the configured OpenAI model, requests structured output and checks references | [Provider boundary](../app/analysis.py). Model ID can be changed through the environment. The [live check](../docs/quality.md#live-ai-check) found a missing action despite valid quotes. Real-world accuracy remains unmeasured. |
| Reviewer | Checks underlying messages, corrects the working view and confirms in the current tab | No autonomous email, payment, task assignment or external approval. Source text can be incomplete. |

**Intended use.** Help a project lead prepare questions for a meeting. An inferred owner is a person to ask. Confirmation means the reviewer has checked this draft.

**Excluded uses.** Do not rely on this pilot for safety clearance, rail dispatch, operational control, employment evaluation, task allocation based on personal traits or decisions about an individual's rights. A rail-themed example does not settle the legal classification of a deployed system. Reassess before integrating with any such process.

## Decisions for the accountable organisation

| Question | Review work | Evidence required |
| --- | --- | --- |
| Does the Act apply to this mode and these parties? | Check territorial scope, AI system definition, intended purpose and actual roles. Identify providers and deployers, including the party offering the integrated app. | Role and scope assessment under Arts. 2–3 |
| Is the use prohibited or high-risk? | Screen Art. 5, then Art. 6 and Annexes I and III. Consider regulated product safety functions and any change to employment or infrastructure use. Document any reliance on an exception. | Signed assessment with reasons and review triggers |
| What must people be told? | Check Art. 50 for the actual interaction and generated content. Retain mode labels, opt-in and draft warnings. Test that reviewers can distinguish a suggestion from a source fact. | Screenshots and user comprehension check |
| Do users have appropriate skills? | Review Art. 4. Train reviewers on missing history, source verification, conflicts, override and incident reporting. | Training record and named escalation contact |
| What obligations and dates apply? | Check the current consolidated law, official implementation timeline, role-specific duties and any sector rules. Reassess material changes to model, design, audience or purpose. | Dated review by accountable lead before expansion |

## Failure modes to test

| Failure | Existing mitigation | What still needs testing |
| --- | --- | --- |
| Approval withdrawn later in a thread | Chronological evidence and editable status | Cedar drainage with reordered or partially missing replies |
| Wrong person inferred as responsible | Evidence links and owner corrections | Multiple people with the same role and indirect language |
| One topic split into several | Side-by-side branches and source messages | [Unlabelled run](../benchmarks/v1/unlabelled.json) predicted 16 branches against 12 |
| Text inside email attempts to instruct a model | Model instructions, structured responses, quote checks and no action tools | Adversarial fictional content after provider testing is authorised |
| Reviewer trusts an accurate quotation used out of context | Open the source and verify the full timeline | Independent review of decision meaning and the first action |

For a serious discrepancy, pause the affected use, verify against the original conversation and escalate through an approved private channel. Capture a synthetic reproduction. Keep real messages outside Git. Record the model, version, reviewer, resolution and decision to resume in the appropriate system.

[EU AI Act on EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng) · [European Commission implementation information](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) · [Quality and limitations](../docs/quality.md)
