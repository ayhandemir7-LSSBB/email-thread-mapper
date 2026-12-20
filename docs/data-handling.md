# Local pilot data flow

**Use synthetic content first.** The app has no inbox connection, email sending, attachment analysis, account database or hosted deployment. Do not expose the local listener through a tunnel or public network.

| Stage | What crosses the boundary | How long it is used |
| --- | --- | --- |
| Select | The browser holds the chosen file or pasted text. | Until cleared, replaced or submitted |
| Review messages | The file bytes or pasted content go to the local Python process. The parser returns the recovered messages, subject, PDF page references and warnings. | The app keeps no thread database. The page holds the preview. |
| Open example | The bundled fictional PDF and manual map load locally. | The current page |
| Map this thread | With a configured API key and a positive confirmation, the app sends subject, message IDs, sender labels, dates and extracted bodies to OpenAI. It sends no PDF bytes, EML attachments or page metadata. | The request uses `store=False`. Verify applicable provider terms independently. |
| Review edits | Owners, status and estimates update in the current page. | Until cleared or the page closes |
| Clear | The app removes its working data and ignores stale responses. | This cannot recall an already submitted request. |

## Before a real pilot

- Obtain permission to use a closed thread. Remove names and other identifiers, including contact details in signatures, client references, commercial terms and sensitive project details. The app does not redact automatically.
- Agree which data may leave the device, permitted processing regions and retention terms. Check confidentiality obligations, the provider agreement, applicable Canadian and European rules and AI classification. No compliance determination has been made.
- Avoid screenshots, shared devices and debugging tools that capture content. Browser or operating system recovery data, network infrastructure and provider handling fall outside the application's clear control.
- Use only trusted exports. The local pilot is not hardened for anonymous public uploads. If hosting is considered, assess authentication, tenant isolation, upload limits, document isolation, abuse controls and the logging path first.
- Keep real files and credentials outside Git. Store local configuration only in the environment or an ignored `.env`. An ignore rule does not remove previously committed files.
