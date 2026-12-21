# Quality report · 21 December 2026

[Home](../README.md) · [Test cases](../benchmarks/v1/README.md) · [Scoring rules](evaluation.md) · [Next work](../board/README.md)

**What passed.** The app recovered all 72 source messages in three file formats. The quick map matched every reference decision on the structured development set. Removing topic labels lowered decision F1 to **80%**. The first improvement target is grouping related replies without explicit headings.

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
| Pending | Physical iPhone and live AI | Browser emulation cannot verify hardware behaviour. No paid provider request or real email was used. |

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
