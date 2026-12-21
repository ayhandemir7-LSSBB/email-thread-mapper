# Email Thread Mapper

**Find the decision holding up a client project.** Turn a saved email thread into a one-page rail map with source messages, unresolved decisions and a suggested first call.

[Open the live demo](https://email-thread-mapper.onrender.com/) · [Sign in to the workspace](https://email-thread-mapper.onrender.com/workspace) · [Run locally](#run-locally) · [Repository guide](docs/repository.md)

<p align="center">
  <img src="visuals/1-how-it-works.png" width="31%" alt="Original concept from intake to briefing">
  <img src="visuals/2-thread-map.png" width="31%" alt="The main line splits into utilities, track time and cost split">
  <img src="visuals/3-unblock-plan.png" width="31%" alt="Open decisions ranked by owner, urgency and cost">
</p>

*Original concept visuals. The first version accepts a PDF, an EML or pasted text. Inbox access, email forwarding and attachment processing are outside this version.*

## Try the example

The public demo opens directly on the fictional Main St grade crossing upgrade. In the local app or private workspace, select **Open example**. No API key is needed. The operator has agreed to night work, but the permit and the funding question still hold up installation.

The worked example puts all three open decisions with the City. A conversation with the City PM and City finance could address them together. Open the cited messages and check what they actually say. The utility confirms a permit is needed. The supplied emails alone do not prove whether anyone has applied.

[Sample two-page PDF](examples/main-st.pdf) · [Same thread as text](examples/main-st.txt) · [Manual annotations](examples/main-st.json)

## Hosted pilot

The public link opens a fixed, hand-mapped conversation. Click **M5** to check the permit requirement. Edit the utility decision and mark it decided to see the remaining funding issue. **Reset demo** restores the original example. Changes stay in your tab.

Choose **Sign in** and enter the workspace password. You can enter any username or leave it blank. Invited reviewers can select **Use an access code**. To test the parser without sharing your own email, select **Try the sample PDF**. Check the eight messages in date order, then choose **View the sample map** to compare them with the hand-mapped example. This path makes no model requests. To test a file upload yourself, download the [sample PDF](https://email-thread-mapper.onrender.com/assets/main-st.pdf), select it in the workspace and choose **Review messages**.

Submitting a file or pasted text sends it to the app server in Frankfurt for preview. Only use permitted, redacted material. AI analysis requires a configured OpenAI API key and separate confirmation. Without a key, you can preview the messages and explore the hand-mapped example. Sign out after use. Sessions end after four hours or when the instance restarts or sleeps.

[Setup, access codes and pilot limits](docs/hosting.md) · [Data handling](docs/data-handling.md)

## Run locally

Use Python 3.12. Run these commands in a terminal on macOS or Linux with access to the private repository. Skip the first two commands if you are in the project directory.

```sh
git clone https://github.com/ayhandemir7-LSSBB/email-thread-mapper.git
cd email-thread-mapper
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app
```

Open the local address printed in the terminal. The example and message preview work without a key. For optional model analysis, copy `.env.example` to `.env`, set `OPENAI_API_KEY` and restart. Keep that file private.

## Bring a saved thread

| Input | What to provide | What to check |
| --- | --- | --- |
| PDF | Save or print the conversation as a PDF with selectable text | Expand earlier replies before saving. Check missing or reordered pages. |
| EML | Save the latest email with quoted history included | Hidden replies, attachments and other branches may be missing. |
| Paste | Copy the thread with sender and date lines | Leave the quoted headers in place so messages can be separated. |

1. Review the parsed timeline and warnings. If extraction is incomplete, expand the original thread and export again or paste the missing history.
2. For optional analysis, approve sending the recovered text to OpenAI. Inspect cited messages alongside the suggested decisions.
3. Correct owners, statuses, urgency and rough costs. Confirm the brief when it reflects your understanding. Clear the session when finished.

Pilot limits are 12 MiB per file, 80 PDF pages, 180,000 characters and 300 messages. These are app settings. The parser recognises common English headers and warns when it cannot reconstruct the order.

Scanned PDFs need a readable text layer. Password-protected PDFs require an unlocked copy. The app cannot recover messages omitted from the original export. All assessments require review.

## Data handling

Start with the included fictional example. The local app previews content on your machine. The hosted workspace processes it on the server. Neither app connects to an inbox. Enabling model analysis sends text to an external provider and can incur charges. Check applicable terms and processing locations before using confidential data.

[Review the data flow and pilot checklist](docs/data-handling.md)

## Development

Use a feature branch and follow [the engineering guide](agents.md) and [the acceptance criteria](project_structure.md). Install `requirements-dev.txt` and run `python -m pytest -q`. Run `node --test tests/plan.test.cjs` to check the review and ranking logic. See [evaluation](docs/evaluation.md) for the manual rubric. Offline tests verify the sample and code behaviour. They do not measure performance on real client threads.

After a release, run `python scripts/check_deployment.py` to verify the public demo and access controls. Add `--sign-in` to check the sample shortcut, PDF, EML and pasted text previews, and sign-out. This check uses fictional data and makes no model requests.

The model is configurable. See OpenAI's [model documentation](https://developers.openai.com/api/docs/models/gpt-6-luna), [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) and [retirement schedule](https://developers.openai.com/api/docs/deprecations).

## Project materials

[Original brief](docs/project-idea.md) · [Pitch deck](pitch/thread-map-pitch.pptx) · [Video](pitch/thread-map-pitch.mp4) · [Storyboard](pitch/video-storyboard.md) · [Share copy](pitch/share-copy.txt)

Created by Ayhan Demir. The grade crossing scenario and its participants are fictional.
