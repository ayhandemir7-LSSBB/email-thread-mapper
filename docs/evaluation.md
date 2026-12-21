# How to check a map

[Results](quality.md) · [Reference cases](../benchmarks/v1/README.md) · [Pilot plan](../gtm/README.md)

## Offline regression

Run `python -m pytest -q` and `node --test tests/plan.test.cjs` from the repository root. No API key is required. The JavaScript tests use Node's built-in test runner. Node is only needed for development.

The [fictional thread](../examples/main-st.pdf) was transcribed from the [worked example](project-idea.md). The [manual brief](../examples/main-st.json) supplies the offline demo. The [independent rubric](../tests/test_reference.py) checks the expected evidence anchors, decisions, owners, signal states and dependencies. Negative tests deliberately change answers to confirm the checks catch discrepancies.

| Example evidence | What it establishes | What needs review |
| --- | --- | --- |
| M2, signals lead | An upgrade was proposed | Whether anyone approved it outside this thread |
| M5, utility | Relocation needs a permit | Filing status and responsible person |
| M4 and M6, contractor and operator | Night work was requested and agreed after the timetable change | Exact nights |
| M7 and M8, finance and project team | Payment was questioned and a breakdown sent | Final split and length of any delay |

The annotations use the brief's sample owners, urgency and cost bands. Some assignments depend on context outside the eight message bodies. The example marks them as inferences. The time since the last reply has no reference date, so the app does not calculate it.

## First user review

1. Ask which mail client and export the director uses, how often threads arrive, how many people participate, and how long the last one took to reconstruct.
2. With permission, choose a closed, redacted thread. Keep it outside Git. Confirm what processing is allowed before any model call.
3. Have the director independently record the expected topics, decisions, owners and dependencies, including unknowns. Keep these notes out of the model input.
4. Compare the PDF preview with the original. Record missing or duplicated emails and order errors separately from extraction mistakes.
5. For each decision, record correct, missed or unsupported. For matched decisions check owner and status independently. Check every blocker against a source quote. Review disagreements with the director.
6. Ask which first action the director would take, what the page should show first and what still required reading the original. Record actual preparation time and corrections.

The offline checks establish behaviour on a controlled example. They cannot establish accuracy on unseen threads or measured time savings. Agree pilot thresholds with the first user after observing the workflow.

## Three long threads

The [answer key](../benchmarks/v1/expected.json) records the intended messages, branch states, dependencies, owners, decisions and first steps. The [source emails](../benchmarks/v1/threads/) are fictional. Each thread has 24 emails. Keep the key and score reports out of the model input.

| Browser rules | Decision precision | Recall | F1 | Report |
| --- | ---: | ---: | ---: | --- |
| First version, topic headings intact | 85.71% | 92.31% | 88.89% | [Baseline](../benchmarks/v1/baseline.json) |
| Current, topic headings intact | 100% | 100% | 100% | [Current](../benchmarks/v1/current.json) |
| Current, topic headings removed | 83.33% | 76.92% | 80% | [Harder variant](../benchmarks/v1/unlabelled.json) |

Run these from the project root after installing the development requirements and Node.

```sh
python -m scripts.thread_samples /tmp/thread-examples
python -m scripts.evaluate
python -m scripts.evaluate --strip-topics
```

The [evaluator](../scripts/evaluate.py) first checks text, PDF and EML against the independently split source records. It compares identifiers, order, sender, date, subject and whitespace-normalised body. All 216 message comparisons passed across the nine exports. Each of the 72 original messages counts only once for mapping. Removing the leading topic tags happens after parsing.

For each reference branch, take the best unused overlap of message IDs in reference order. Require at least 50% intersection over union. Each predicted decision can match only one remaining reference, with matching branch, source message, state and owner. Precision is matches divided by predictions. Recall is matches divided by references. F1 is their harmonic mean. Source quotes must pass validation. The wording, first-step recommendation, urgency and cost still need human review.

These are development examples used to tune the browser rules. The harder variant uses the same content. It over-splits 12 branches into 16 and misses three of 13 decision matches, including an unassigned overtime approval. Keep separate results for unseen cases and for any provider evaluation. Only add `--use-ai` with explicit permission for three billable requests on fictional material. Record the model and date separately.
