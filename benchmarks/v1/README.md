# v1 · Three fictional handovers

[Project](../../README.md) · [Expected outcomes](expected.json) · [Results and reproduction](../../docs/quality.md)

Each source contains 24 messages, newest first. The timeline numbers messages oldest first. Read the expected outcomes only after trying a case if you want to test your own judgement.

| Try it | Source | Download | Decisions | Expected finding |
| --- | --- | --- | ---: | --- |
| [Harbour Road](https://email-thread-mapper.onrender.com/?example=harbour) | [Text](threads/harbour.txt) | [EML](https://email-thread-mapper.onrender.com/assets/harbour.eml) | 3 | Get signed utility clearance and standby approval before releasing the order. |
| [North Quay](https://email-thread-mapper.onrender.com/?example=quay) | [Text](threads/quay.txt) | [EML](https://email-thread-mapper.onrender.com/assets/quay.eml) | 4 | Check the low-tide inspection and replacement signs. The kiosk can wait. |
| [Cedar Depot](https://email-thread-mapper.onrender.com/?example=cedar) | [Text](threads/cedar.txt) | [EML](https://email-thread-mapper.onrender.com/assets/cedar.eml) | 6 | Recheck drainage and night training. Nobody was named to approve overtime. |

Select **Examples** on the public page to download a case. For PDF and plain-text copies as well, run `python -m scripts.thread_samples outputs/examples` after installing development requirements. The script creates three PDFs and a ZIP with all nine files. The formats repeat the same content.

## What the reports contain

- [Baseline](baseline.json) captures the first pass of the browser rules before refinement.
- [Current](current.json) uses the source text with its topic headings.
- [Unlabelled](unlabelled.json) removes leading topic headings from the parsed message bodies before grouping.
- [Expected](expected.json) defines the main timeline, branch memberships, owners, statuses, dependencies and decision anchors. It also contains suggested next steps for human review.

The hosted service reads the three source text files at startup. Keep their paths stable. The answer key and scores stay out of public requests. The [evaluator](../../scripts/evaluate.py) uses the parser and the actual browser rule functions. [Regression tests](../../tests/test_benchmark.py) check for missing reference messages, false matches and score changes.
