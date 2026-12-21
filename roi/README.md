# ROI · What would make the pilot worthwhile?

[Home](../README.md) · [Pilot scorecard](../gtm/README.md) · [Quality results](../docs/quality.md) · [Board](../board/README.md)

**Illustration only.** The [pitch](../docs/project-idea.md) assumes two hours of manual work per thread and four threads per month. That is 96 hours of work per year. Only a measured reduction in that workload counts as potential time saved.

## Example for one reviewer

Assume 48 threads a year and a fully loaded labour rate of €60/hour. Include export, redaction, upload, reading, verification and corrections in the assisted time. For illustration, allow €240/year for total incremental costs. Replace all assumptions with pilot data.

| Assisted time per thread | Annual hours recovered | Capacity value | Less assumed cost | Illustrative ROI |
| --- | ---: | ---: | ---: | ---: |
| 120 min | 0 | €0 | −€240 | −100% |
| 90 min | 24 | €1,440 | €1,200 | 500% |
| 60 min | 48 | €2,880 | €2,640 | 1,100% |
| 30 min | 72 | €4,320 | €4,080 | 1,700% |

At these assumptions, the pilot breaks even at **five minutes saved per thread**. Recovered capacity only creates financial value if the organisation can put it to use. The €240 allowance is hypothetical. The hosting plan is free, while AI usage, onboarding, maintenance and governance can carry costs.

## Calculation

- Annual hours recovered = threads per month × 12 × (manual minutes − assisted minutes) / 60.
- Capacity value = annual hours recovered × hourly rate.
- Total cost = hosting + actual API usage + onboarding + support + governance, on the same annual basis.
- Net benefit = capacity value − total cost.
- ROI = 100 × net benefit / total cost. Report hours and net benefit alone if cost is zero.
- Break-even minutes per thread = 60 × total cost / (annual threads × hourly rate), with a positive rate and volume.

## Replace assumptions with observations

Choose comparable unseen cases, alternate the order of methods across reviewers and avoid having one person time the same thread twice. Start when the case arrives and stop when the reviewer can defend the first action with evidence. Count failed attempts, including reverting to the manual workflow. Report quality alongside time. A fast answer that misses a critical blocker needs separate review.

| Input to collect | Unit | Source | Status |
| --- | --- | --- | --- |
| Eligible volume | Threads/month | Pilot owner estimate checked against actual workload | Pending |
| End-to-end time, manual and assisted | Median minutes and range | Timed observation | Pending |
| Rework and critical misses | Count and minutes | Independent reviewer | Pending |
| Labour rate and utilisation | €/hour and share of recovered capacity used | Finance or project owner | Pending |
| Direct and indirect cost | €/year | Billing records and support time | Pending |

Do not add assumed delay avoidance, safety benefits or dispute savings without separate evidence. Keep personal time sheets, mail and billing exports outside Git.
