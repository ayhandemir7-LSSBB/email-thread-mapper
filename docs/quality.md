# Quality report · 21 December 2026

[Home](../README.md) · [Test cases](../benchmarks/v1/README.md) · [Scoring rules](evaluation.md) · [Next work](../board/README.md)

**What passed.** The app recovered all 72 source messages in three file formats. The quick map matched every reference decision on the structured development set. Removing topic labels lowered decision F1 to **80%**. The first improvement target is grouping related replies without explicit headings.

## Automated checks

**135 of 135 tests passed.** The 124 Python and 11 Node tests include [provider input and price checks](../tests/test_priority.py), [long analyses](../tests/test_passages.py) and [priority calculations](../tests/plan.test.cjs). Ruff lint and formatting passed. Both v1 reports matched the tracked files exactly.

The test suite runs offline. The separate [live AI check](#live-ai-check) tests the hosted provider path.

## Priority checks

The [Harbour Hall case](../examples/priority-demo.txt) contains 12 fictional messages. The simple closing list provides three open actions. We checked the following quick map results against the [scoring formula](evaluation.md#priority-matrix). These values test the rules and arithmetic. AI may weigh the wording differently.

| Action | Impact, deadline, dependency, delay risk | Expected | Observed |
| --- | --- | --- | --- |
| Inspection fee | 4, 4, 4, unknown | Critical · 90 | Critical · 90, quoted EUR 480 |
| Contact sheet | 2, 2, unknown, unknown | Medium · 50 | Medium · 50 |
| Optional badge colour | 1, 0, 0, unknown | Low · 18 | Low · 18 |

In Chromium and WebKit the reviewer filtered to the optional action, moved all four factors to 4, changed cost and effort, and saved. The action moved to first place at 100. Its original quote remained accessible. The Flow view updated the first contact. The private 29-email quick map also passed the mobile and desktop regression checks. Browser emulation is separate from testing a physical device.

The [hosted follow-up](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pulls?q=is%3Apr+head%3Afeature%2FM3-M4-priority-matrix) records the release status and any separate provider result. The v1 decision benchmark does not score urgency.

## Numbered PDF check

The owner supplied an 11-page fictional export. We counted its numbered messages independently, checked their dates and senders, then compared the quick map with the printed groups and the final email. Only the aggregate results and newly written synthetic tests are in Git.

| Check | Earlier version | Updated quick map |
| --- | --- | --- |
| Message boundaries | 30 entries including a false message from the index | 29 of 29 message bodies and senders matched |
| Dates | 12 of 29 | 29 of 29 in chronological order |
| Topic groups | A header was mistaken for a topic | 18 on the main track, six and five on the two side tracks |
| Closing lists | One open item, no confirmed decisions | Six decisions, five open items and two handovers, each with a link to the closing email |

The export explicitly labels branches and includes the closing lists. This checks recovery of those labels and lists. Inferring the same structure from an unlabelled conversation is a separate task. An incomplete recap can omit earlier decisions. Check every source before acting.

Chromium and WebKit passed the private upload, branch, citation, handover, search and filter checks at 320 × 568, 390 × 844 and 1440 × 900. The screenshot uses a separate fictional gallery example.

<img src="screenshots/printed-map.png" width="300" alt="Gallery opening quick map showing the Access and Lighting branches and an action owner for each">

## Decision quality

Each reference pairs a topic with a source message, state and owner. Matching is one-to-one. The score does not evaluate wording, whether the proposed first call is best, or the real-world truth of an email. [Full matching rules](evaluation.md#three-long-threads)

| Run | Correct / predicted | Correct / expected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [First rules, with headings](../benchmarks/v1/baseline.json) | 12 / 14 | 12 / 13 | 85.71% | 92.31% | 88.89% |
| [Current, with headings](../benchmarks/v1/current.json) | 13 / 13 | 13 / 13 | 100% | 100% | 100% |
| [Current, headings removed](../benchmarks/v1/unlabelled.json) | 10 / 12 | 10 / 13 | 83.33% | 76.92% | 80% |

| Same cases, headings removed | Email topic assignments | Predicted / expected branches | Matched decisions | Review |
| --- | ---: | ---: | ---: | --- |
| Harbour Road | 16 / 24 | 5 / 3 | 2 / 3 | Check clearance in M22 and the extra split. |
| North Quay | 21 / 24 | 5 / 4 | 4 / 4 | All decisions matched despite one extra branch. |
| Cedar Depot | 20 / 24 | 6 / 5 | 4 / 6 | Check the roster and unassigned overtime in M23. |
| Total | 57 / 72 | 16 / 12 | 10 / 13 | Three missed matches and two unsupported matches by the rubric. |

The full set matched 12/12 branch states, owners and dependency flags. The harder run matched 10/12 on each of those checks. Both got all three main statuses right. The cases were used to develop the rules. Removing labels tests sensitivity on the same emails. A fresh, independently annotated set and an approved model run are still needed.

## Release check

The table below preserves the original PR 6 results. See [automated checks](#automated-checks) for the latest counts.

[PR 6](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/6) · [Application commit 9d608d1](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/commit/9d608d12dc2102420894b1fc3b949fc1a2af8b82) · [Live app](https://email-thread-mapper.onrender.com/)

| Check | Result | Coverage |
| --- | --- | --- |
| Python | 71 passed | Parsing, evidence, reference scores, negative cases, hosted routes, login, privacy and consent |
| Node | 4 passed | Ranking, owner changes, resolving and reopening dependencies |
| Ruff | Passed | Static checks and formatting |
| Handbook | 187 local links and image references verified across 18 Markdown files | Link targets, sections and embedded screenshots |
| Import | 216 / 216 message matches | 3 cases × 24 emails × 3 formats, with 72 distinct emails |
| Browser | Chromium and WebKit passed | Five sizes per engine, five loading milestones, tap and hold, confirmation dialog, corrections, search, favourites, reset, login, private PDF, EML and paste, sign-out |
| Live Render | Passed | Public demo, access restrictions, exact JS and CSS bundle comparison, three public 24-message timelines and EML files, blank username, four signed-in sample previews and sign-out |
| Pending at PR 6 | Physical iPhone and live AI | No real email or paid provider request was used in that release check. See the later [AI check](#live-ai-check). |

### Screenshots and viewport coverage

<p>
  <img src="screenshots/phone.png" width="31%" alt="Main St crossing with three topic branches">
  <img src="screenshots/five-branches.png" width="31%" alt="Cedar Depot with five topic branches">
  <img src="screenshots/branch.png" width="31%" alt="Opened branch with the original utility email">
</p>

[Loading phases](screenshots/loading.png) · [Desktop](screenshots/desktop.png)

The walkthrough checks for horizontal overflow, visible connectors, side-by-side nodes and the bottom of the dependency line within the viewport. It uses fictional examples, with reduced motion for layout checks and normal motion for the loading sequence. Sizes are CSS pixels.

| Width × height | Case | Branches | Result in both engines |
| --- | --- | ---: | --- |
| 320 × 568 | North Quay | 4 | Fits |
| 375 × 667 | Cedar Depot | 5 | Fits |
| 390 × 844 | Main St | 3 | Fits |
| 430 × 932 | Harbour Road | 3 | Fits |
| 1440 × 900 | Harbour Road | 3 | Fits |

## Live AI check

**Access restored on 21 December 2026.** After the owner added credits, the [hosted workspace](https://email-thread-mapper.onrender.com/workspace) on [365412a](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/commit/365412a88bb3b2e151083bb5d8eab73822965667) returned a Main St brief in 18.5 seconds. All eight messages were represented and all 12 excerpts matched their cited bodies after whitespace normalisation. The configured default was `gpt-6-luna`. The app did not return a model receipt or cost.

Comparing cited actions and states with the [reference](../examples/main-st.json) gives three of four matches. The permit requirement appeared in a topic but was missing as an action. The model returned Waiting for the main track, while the reference says Blocked. Two inferred owners were left unspecified. This single example measures coverage separately from owner agreement and the v1 benchmark.

### Long thread AI checks

The [first hosted check on PR 11](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/11) recovered 29 messages from the numbered PDF. The AI request ended in `response_validation` after 41.3 seconds. No brief was shown. That category could not identify which rule failed.

For 12 or more messages the [new analysis path](../app/passages.py) asks the model to select numbered passages and assign every message to a topic. This cut-off keeps the eight-message reference on the existing short path. It is an engineering choice that has yet to be benchmarked. Large inputs combine adjacent passages within each message to limit the index to 850 entries. Both paths check the final quotes and the complete timeline.

| Check | Result | What it establishes |
| --- | --- | --- |
| Simulated response using the reviewed PDF | 29 messages, 255 passages, 11 closing items and their owners preserved | The app can rebuild exact citations from a supplied answer. The simulation makes no prediction about model recall. |
| Offline failure cases | Invented keys, missing messages, empty evidence, invalid topic numbers and altered quotes rejected | Invalid maps cannot pass these checks. |
| Large synthetic input | 300 messages kept their original words within the passage limit | Index coverage only. No live request at that size. |

The [hosted follow-up on PR 12](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/pull/12) completed in 42.2 seconds. It returned 141 matching excerpts, all six confirmed decisions and all five open items. Nine of those 11 owner labels matched. Two handovers appeared as decisions. Four other actions were also included. This predates the priority matrix.

### Earlier credit issue

**Follow-up on 21 December 2026.** After Render [deployed PR 9](https://dashboard.render.com/web/srv-dck3ns8m7kps73bvp1og/deploys/dep-dckjbbc9v7es73bpmvig), sign-in and preview passed for all eight fictional [Main St messages](../examples/main-st.txt). The owner-approved analysis returned no brief. The server recorded `credits_exhausted`, the [category](../app/diagnostics.py) for OpenAI's `credit_balance_exhausted` error. Sign-out and access denial after sign-out passed.

### Initial check before diagnostics

On 21 December 2026 the Frankfurt service was running [d022e26](https://github.com/ayhandemir7-LSSBB/email-thread-mapper/commit/d022e26d0eb78d9b5aaccd20dc1cb67d1c83ab18). Render reported the [settings deployment](https://dashboard.render.com/web/srv-dck3ns8m7kps73bvp1og/deploys/dep-dckdn7l6e07s73fnc1vg) live.

| Test | Result |
| --- | --- |
| Public demo | Health check passed. All three 24-message timelines and downloadable EML files matched the repository fixtures. |
| Access control | A blank username worked with the workspace password. Signed-out analysis and post-logout preview were denied. |
| Preview | The sample, PDF, EML and pasted text each returned all eight Main St messages. AI was available for the three private inputs and disabled for the sample shortcut. |
| Optional AI | One owner-approved request used [eight fictional messages](../examples/main-st.txt). The app returned HTTP 400 without a brief. Its generic error did not identify an upstream status or cause. No model quality score was computed. |

The workspace checks for a configured key before a provider call. The [hosting guide](hosting.md#verify-the-live-service) explains how to check live access separately.

### Diagnostic coverage

The [offline checks](../tests/test_diagnostics.py) exercise the pinned SDK against a simulated failure and distinguish authentication, model access, request format, quota, spending and rate limits. The [hosted checks](../tests/test_hosted.py) verify that consent and preview mismatches never generate a provider warning. An extraction failure records a [fixed category](hosting.md#diagnose-an-ai-failure) on the server. No prior failure can be reclassified from the browser's HTTP 400 alone.

## Walkthrough checks

Both [Cedar Depot videos](../demo/README.md) decoded through the last frame. Each 1080p copy has 3,574 frames at 24 fps, a 2:29 runtime, English audio, seven chapter markers and 31 timed captions. Each caption was checked against its script and sampled in the picture. Both closing QR codes decoded to the [public Cedar Depot case](https://email-thread-mapper.onrender.com/?example=cedar).

## Reproduce

Use Python 3.12 and a current Node runtime in a virtual environment at the repository root. No key is required.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
node --test tests/plan.test.cjs
python -m ruff check .
python -m ruff format --check .
python -m scripts.evaluate
python -m scripts.evaluate --strip-topics
python -m scripts.check_docs
```

For the optional browser run, install Playwright and its browser dependencies locally. The script uses the OpenSSL command to generate a temporary local HTTPS certificate. It binds to loopback, uses a disposable password and disables the provider for the run.

```sh
python -m pip install playwright
python -m playwright install chromium webkit
python -m scripts.check_mobile --screenshots outputs/screens
python -m scripts.check_mobile --browser webkit
```

Inspect captures before copying them into `docs/screenshots/`. Use only bundled examples. After a release run `python scripts/check_deployment.py`. Add `--sign-in` to verify the private sample paths with the [existing service](hosting.md#verify-the-live-service).

## Track changes over time

Keep the original baseline. Review differences against the [reference file](../benchmarks/v1/expected.json) before updating the two current reports. Explain each improved or lost match in the PR and record the commit, settings and case version. The tests fail if a score changes silently. Create a new version for new inputs or changed reference judgements. Record provider results separately with model ID, date and cost. Never replace the first-pass score on a held-out set.
