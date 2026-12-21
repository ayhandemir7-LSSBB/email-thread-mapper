# GDPR · Data review for the pilot

[Home](../README.md) · [Technical data flow](../docs/data-handling.md) · [AI review](../eu-ai-act/README.md) · [Board D1](../board/README.md)

**Review status · 21 December 2026.** This is an engineering inventory and a checklist for the accountable organisation. Legal scope, lawful basis, contracts and acceptance of risk remain open. No organisation has signed off a client deployment through this document.

## What happens to a thread

| Step | Data and destination | Existing control | Remaining question |
| --- | --- | --- | --- |
| Public examples | Synthetic threads served from Render. Infrastructure may process request metadata. | Fixed set, private uploads require a session | Check access logging and retention with the host. |
| Sign-in | A password or guest code goes to the service. The optional username stays in the browser. | Secure HTTP-only session cookie, in-memory quotas and expiry | A shared password does not establish who acted. Choose individual access and a revocation owner. |
| Review messages | Full file or pasted text goes to Frankfurt in hosted mode. A local preview runs on the local machine. | In-memory parsing with a short-lived hosted child process | EML attachments travel with the file even when ignored. Remove them and unrelated content before upload. |
| Quick map | Recovered messages, inferred topics, corrections and favourites in the browser | No model call. No app database of threads. | Shared devices, browser recovery and screenshots may expose data. |
| Optional AI | Subject, dates, sender labels, message IDs and extracted bodies go to OpenAI | Separate opt-in, recent-preview match on the hosted route, `store=False` | Confirm the actual account's retention, processing locations, subprocessors and contract. The flag alone does not guarantee immediate deletion. |
| End session | A digest of the most recent hosted preview, session data and rate counters can remain in process memory | Preview replaces the digest. Sign-out revokes the session. Session lifetime is up to four hours. | Clearing a page cannot withdraw submitted data. Document host, browser and provider retention separately. |

Possible personal data includes names, addresses, signatures, opinions, timestamps, identifiers inside quoted replies and inferences about responsibility. A job title and project name can identify someone even after removing a name. Start with the fictional files.

## Review before using client data

| Owner role | Decision or evidence needed | GDPR reference | State |
| --- | --- | --- | --- |
| Organisation and privacy lead | Determine territorial scope and who controls purposes and means. Assign controller and processor roles for each party. | Arts. 3, 4, 24, 28 | Open |
| Controller | Define a specific purpose and lawful basis. Assess any special categories separately. Remove unnecessary messages, identifiers and attachments. | Arts. 5, 6, 9, 25 | Open |
| Privacy lead | Determine notices for senders and other people mentioned. Provide a contact and a tested process for access, correction, erasure and other applicable rights. | Arts. 12–22 | Open |
| Procurement and privacy | Review processing terms, recipients, subprocessors, access from abroad and any required transfer safeguards. Frankfurt hosting alone does not settle this. | Art. 28 and Ch. V | Open |
| Security lead | Review authentication, least privilege, incident handling, retention, deletion and access logs. Record processing activities where applicable. | Arts. 30, 32–34 | Partial engineering controls |
| Privacy lead | Screen risks to people. Complete a DPIA before likely high-risk processing and address any continuing high risks. | Arts. 35–36 | Open |

The checkbox describes the reviewer's choice to send the displayed text to a provider. It does not establish a lawful basis for processing everyone mentioned. Confirm confidentiality and any applicable Canadian or other local rules independently.

## If unexpected data is uploaded

Stop further submissions. Do not copy the content into a ticket or this board. Clear the view and sign out. Contact the responsible privacy or incident lead through the approved private channel. Record the time, destinations, affected categories and actions in the approved incident system. Revoke compromised credentials and involve the relevant providers if necessary.

Assess notification duties immediately. Under Article 33, a processor informs the controller without undue delay. A controller generally notifies the competent authority without undue delay and where feasible within 72 hours of awareness unless a risk to people is unlikely. Assess high-risk notifications to affected individuals under Article 34, including the applicable exceptions.

## Evidence to retain outside Git

Record the reviewer, date, case scope, authorised recipients, safeguards, retention schedule and review trigger. Add only a non-sensitive decision ID and status to the [board](../board/README.md).

[GDPR text on EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/) · [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data) · [Access and hosting](../docs/hosting.md)
