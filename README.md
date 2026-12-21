# Email Thread Mapper

**Which decision is holding up the project, and who needs to act?** Turn a saved conversation into a map of topics, open questions and owners. Tap a branch to read the emails behind it.

[Try the live example](https://email-thread-mapper.onrender.com/?example=cedar) · [Watch the 2:29 demo](demo/Email-Thread-Mapper-Sarah.mp4) · [Sign in](https://email-thread-mapper.onrender.com/workspace) · [Project board](board/README.md) · [Decisions](board/decisions/README.md) · [Quality results](docs/quality.md)

## Can Cedar Depot open?

One email approves a drainage fix. Five messages later, the inspector withdraws that approval. Follow the 24-email conversation from the first sign-off to the retest, then find the overtime decision that still needs an owner.

[![Cedar Depot video preview. Five branches lead to two dependencies holding up handover.](demo/cedar-depot.jpg)](demo/Email-Thread-Mapper-Sarah.mp4)

**[Download the narrated walkthrough](demo/Email-Thread-Mapper-Sarah.mp4)** · 2 min 29 sec · 1080p · English captions · 12 MB

[Chapters and both versions](demo/README.md) · [Subtitles](demo/Email-Thread-Mapper-Sarah.srt) · [Timed script](demo/Email-Thread-Mapper-Sarah-Script.docx) · [Voice track](demo/narration/Email-Thread-Mapper-Sarah.mp3)

Use **Download raw file** if GitHub shows a file page. For someone outside this private repository, attach the video and share the [public example](https://email-thread-mapper.onrender.com/?example=cedar). They can try it without signing in.

## On a phone

<p align="center">
  <img src="docs/screenshots/loading.png" width="31%" alt="Five map-building phases with branch counts and elapsed time">
  <img src="docs/screenshots/five-branches.png" width="31%" alt="Cedar Depot on a 375 pixel screen with five branches and two dependencies">
  <img src="docs/screenshots/branch.png" width="31%" alt="Main St utility branch with an inferred owner, decision and source messages">
</p>

*Actual screens with fictional emails. The centre screen shows why drainage and training hold up handover while spare parts can wait. The last screen opens the evidence in a different case.*

## Try it in a minute

1. Open [Cedar Depot](https://email-thread-mapper.onrender.com/?example=cedar). The free server may take a moment to wake. Public examples need no sign-in or API key.
2. Tap **Drainage**. Read the source email for the failed test. Follow the dashed lines to see which branches hold up handover.
3. In **Decisions**, find the approval with no named owner. Use **Emails** to search and save evidence in the current tab. Edit an assessment to see the plan update.
4. Choose **Reset** to start again. Confirming a brief changes only the current view. It never approves work, sends email or updates a project system.

| Open a case | Emails | What to check | Source |
| --- | ---: | --- | --- |
| [Main St](https://email-thread-mapper.onrender.com/) | 8 | A permit is required. Has anyone filed it? | [PDF](examples/main-st.pdf) · [Hand map](examples/main-st.json) |
| [Harbour Road](https://email-thread-mapper.onrender.com/?example=harbour) | 24 | Which two approvals still block the order? | [EML](https://email-thread-mapper.onrender.com/assets/harbour.eml) |
| [North Quay](https://email-thread-mapper.onrender.com/?example=quay) | 24 | Does an unanswered kiosk question block opening? | [EML](https://email-thread-mapper.onrender.com/assets/quay.eml) |
| [Cedar Depot](https://email-thread-mapper.onrender.com/?example=cedar) | 24 | Who can approve overtime on the night shift? | [EML](https://email-thread-mapper.onrender.com/assets/cedar.eml) |

## Hosted pilot

Open the [workspace](https://email-thread-mapper.onrender.com/workspace). Enter the password with any username or leave the name blank. Invited reviewers can choose **Use an access code**. No installation or personal API key is needed.

1. Choose a PDF with selectable text, an EML with quoted history, or paste the expanded conversation with sender and date lines. **Review messages** sends the input to the server in Frankfurt. Use only permitted, redacted material.
2. Check the timeline for missing replies, duplicates and date warnings. Choose **Build quick map** to group messages in your browser. Check suggestions against the sources.
3. For an AI-assisted brief, choose **Use AI analysis instead**, check permission and select **Map with OpenAI**. This sends the reviewed text to OpenAI and can incur API charges. Check decisions and missing actions against the original. [Owner setup and guest invitations](docs/hosting.md#enable-optional-ai).
4. Confirm any corrections, clear the view and sign out. Maps and favourites have no saved history.

For a numbered PDF, the preview shows the printed reference alongside the chronological message ID. Quick maps can use explicit branch labels and a closing list of decisions and open items. In **Decisions**, scroll past the completed items to see any listed handovers. [See the 29-email check](docs/quality.md#numbered-pdf-check).

For AI maps of 12 or more emails, the app numbers passages and asks the model to select the evidence for each topic and action. The server retrieves the original words. Open a citation to check whether the passage actually supports the conclusion. [Long thread checks](docs/quality.md#long-thread-ai-checks)

The pilot handles up to 12 MiB per file, 80 PDF pages, 180,000 characters and 300 messages. English headers work best. Scanned pages require a text layer. Missing replies, other inbox threads and attachments cannot be recovered. [Data flow](docs/data-handling.md) · [MVP scope](mvp/README.md)

## Which action comes first?

Open **Decisions** to see a matrix of urgency and business impact. Tap a count to see the actions in that group. Open **Score breakdown** for the four ratings, then tap a message ID to check the source. **Edit** recalculates the order in your tab without another AI request.

<img src="docs/screenshots/priority-matrix.png" width="300" alt="Phone view of the Harbour Hall example with three open tasks and the inspection fee ranked first at 90 out of 100">

The app weights business impact at 30%, deadline proximity at 25%, blocking dependencies at 25% and delay risk at 20%. Missing factors use a neutral midpoint and the score is marked provisional. Timing is relative to the conversation. Confirm deadlines before acting on an old thread.

AI suggests the factors in the same request that creates the map. The quick map uses local text rules. A quoted price, a reviewer's cost band and estimated effort have different meanings. [Try the 12-message example](examples/priority-demo.txt) by pasting it into the workspace. [See the scoring rules](docs/evaluation.md#priority-matrix).

## Quality at a glance

| Check | Result on 21 December 2026 |
| --- | --- |
| Automated checks | [135 of 135 tests passed](docs/quality.md#automated-checks) across Python (124) and Node (11). Ruff lint and formatting passed. |
| Mobile and desktop | Chromium and WebKit passed five viewport sizes each, from 320 × 568 to 1440 × 900. Physical iPhone check pending. |
| Import | 72 unique messages matched in PDF, EML and text. All 216 comparisons passed. |
| Quick map with topic headings | 13 of 13 decision matches, 100% F1. First version scored 88.89%. |
| Same emails without headings | 10 matches from 12 predictions against 13 expected, 80% F1. Four extra branches. |
| [Priority matrix](docs/quality.md#priority-checks) | The three fictional actions ranked in the expected order. Editing the factors changed the first action and kept its citation. |
| Numbered PDF · quick map | 29 of 29 messages and dates, three labelled tracks, six decisions, five open items and two handovers. The closing email contained the lists. |
| Hosted OpenAI check · eight messages | Main St returned a brief in 18.5 seconds. All 12 excerpts matched their sources. The brief covered three of four reference decisions and missed the permit action. |
| Hosted OpenAI check · 29 messages | [PR 12](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/12) covered all 11 closing items. Nine owner labels matched. There were six additional entries. |

The F1 scores measure browser rules on fictional development cases. Real-world accuracy remains unmeasured. [Live AI check](docs/quality.md#live-ai-check) · [Reference answers](benchmarks/v1/expected.json) · [Scoring method](docs/evaluation.md) · [Missed decisions](benchmarks/v1/unlabelled.json)

<details>
<summary>Desktop view of Harbour Road</summary>

![Desktop view showing the Harbour Road flow and action list](docs/screenshots/desktop.png)

</details>

## Project handbook

**First feature request · Backlog** · [FR-001 · Which decisions unlock the thread?](board/feature-requests/FR-001-decision-dependencies.md) · [GitHub issue #14](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/issues/14)

| Start here | Use it for |
| --- | --- |
| [Project board](board/README.md) · [Feature requests](board/feature-requests/README.md) | Find the next request, what to reproduce and the checks for completion |
| [Decisions and approvals](board/decisions/README.md) | Review owner choices, implementation details, approval scope, release evidence and open questions |
| [Demo kit](demo/README.md) | Narrated walkthrough, alternate cut, time codes and what to share |
| [MVP](mvp/README.md) · [Delivery cards](project_structure.md) | User journey, acceptance checks and current limits |
| [Go to market](gtm/README.md) · [ROI](roi/README.md) | Pilot interviews, adoption and time-saving assumptions |
| [GDPR](gdpr/README.md) · [EU AI Act](eu-ai-act/README.md) | Data inventory, risks and reviews still needed |
| [Quality](docs/quality.md) · [Engineering guide](AGENTS.md) | Reproduce checks, review changes and deploy |
| [Hosting](docs/hosting.md) · [Code map](docs/repository.md) | Manage access, API setup and the Render service |

## Run locally

Use Python 3.12. The local Gradio app binds to loopback. Keep the terminal open and use the local URL it prints.

```sh
git clone https://github.com/ayhandemir7-LSSBB/email-thread-mapper.git
cd email-thread-mapper
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app
```

You need repository access to clone. The public examples work without it. For optional local AI, copy [.env.example](.env.example) to an ignored `.env` and set `OPENAI_API_KEY` there. Keep secrets out of Git. For browser tests and sample generation, follow [quality checks](docs/quality.md).

## Original project materials

[Product brief](docs/project-idea.md) · [Concept art](visuals/) · [Pitch deck](pitch/thread-map-pitch.pptx) · [Original pitch video](pitch/thread-map-pitch.mp4) · [Storyboard](pitch/video-storyboard.md) · [Share copy](pitch/share-copy.txt)

Created by Ayhan Demir. The scenarios and participants are fictional.
