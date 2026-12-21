# Pilot data flow

**Use synthetic content first.** The app has no inbox connection, email sending, attachment analysis or thread database. Keep the local Gradio listener on loopback. The hosted service uses a separate entry point. Its public map only serves the bundled fictional material. Edits to that example happen in the browser.

| Stage | What crosses the boundary | How long it is used |
| --- | --- | --- |
| Select | The browser holds the chosen file or pasted text. | Until cleared, replaced or submitted |
| Review messages | The local app parses on the same machine. The hosted workspace sends the full file or text over HTTPS to the server in Frankfurt for parsing. Attachments contained in an EML travel with the file and are ignored during extraction. | The browser holds the preview. The hosted app keeps a digest of the most recent preview for that session. |
| Open example | The app supplies the fictional PDF and manual map or a fixed 24-message example for quick mapping. | The current page |
| Build quick map | Browser rules group the recovered messages and suggest decisions. The hosted preview already sent the source to Render. No text goes to OpenAI on this path. | The current tab, including corrections and saved email markers |
| Map with OpenAI | With a configured API key and a positive confirmation, the app sends the thread subject, chronological message IDs, sender labels, dates and extracted bodies to OpenAI. PDF bytes, EML attachments, page numbers and separate printed header metadata are excluded. Summaries written in email bodies are included. | The request uses `store=False`. Check [provider retention](https://developers.openai.com/api/docs/guides/your-data) separately, including abuse monitoring. |
| Review edits | The browser calculates priorities and updates factors, owners, urgency, effort and cost locally. The initial AI analysis includes factor suggestions in the same request. | Until cleared or the page closes |
| Clear | The page removes its working data and ignores stale responses. This cannot recall an already submitted request. | The server-side digest is replaced on a new preview and expires with the session. Sign out to revoke the session. |

For threads with at least 12 messages, the server sends the same reviewed bodies in ordered, numbered passages. The response schema contains generated IDs. The server uses a temporary index to look up selected quotes, then checks them against the messages. This step does not redact the source text.

The password form submits only the password. The optional username stays in the browser. The service verifies the password against an Argon2id hash or accepts a separate invitation code. The app issues a secure HTTP-only cookie. Session records and usage counters live in the single running process. No client content is written to app logs or a thread database by design. Hosting infrastructure can process connection metadata. The preview child has a separate environment and resource limits. It still runs under the same OS identity. See [hosting](hosting.md) for boundaries and limits.

[GDPR inventory](../gdpr/README.md) · [AI review](../eu-ai-act/README.md) · [Invite reviewers](hosting.md#manage-access)

## Before a real pilot

- Obtain permission to use a closed thread. Remove names and other identifiers, including contact details in signatures, client references, commercial terms and sensitive project details. The app does not redact automatically.
- Agree which data may leave the device, permitted processing regions and retention terms. Check confidentiality obligations, the provider agreement, applicable Canadian and European rules and AI classification. No compliance determination has been made.
- Avoid screenshots, shared devices and debugging tools that capture content. Browser or operating system recovery data, network infrastructure and provider handling fall outside the application's clear control.
- Use only trusted exports. Keep uploads restricted to invited reviewers. Review access, isolation, limits, logging and provider handling before expanding the pilot.
- Keep real files and credentials outside Git. Store local configuration only in the environment or an ignored `.env`. An ignore rule does not remove previously committed files.
