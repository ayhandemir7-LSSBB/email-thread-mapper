# How to check a map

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
