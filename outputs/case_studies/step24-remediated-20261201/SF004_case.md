# Evolutionary algorithms

Corrected baseline; independent team review pending. Period 2024-11–2026-10.

![Monthly scores and version comparison](SF004_case.png)

Research and developer activity need not move together. Old-article removal changes the historical media series. The updated lag maxima use corrected data; an exact lag is exploratory, especially with a 12-month boundary and only 24 observations.

| Measure | Current corrected | Previous v1.0.0 |
|---|---:|---:|
| October publications | 35 | 34 |
| October observed PushEvents | 4 | 4 |
| October article URLs | 0 | 0 |
| R | 77.83 | 82.21 |
| D | 29.41 | 29.41 |
| M | 0.00 | 0.00 |
| TMI | 35.75 | 37.21 |
| 3-Month TMI Change | -13.09 | -13.08 |
| Hype Gap | -53.62 | -55.81 |

Whole-window observed totals: 549 matched publications, 614 PushEvents in 5 repositories, and 25 article URLs. Developer/media totals retain source gaps and are lower bounds under this matching policy.

July-to-October TMI contributions: R +2.94, D -9.80, M -6.22 index points.

| Signal pair | Current lag | Current r | Pairs | Previous lag |
|---|---:|---:|---:|---:|
| research to developer | 12 | 0.616 | 12 | 12 |
| research to media | 10 | 0.449 | 14 | 8 |
| developer to media | 4 | 0.401 | 17 | 4 |

A negative maximum means no positive association. Lags are descriptive, not causal or significance-tested. Signals already present at the first month cannot establish their original order of appearance.

Reviewed source examples:

- [research: https://openalex.org/W4408806422](https://openalex.org/W4408806422): Uses multi-objective genetic programming in ensemble classification.
- [github: 15365897](https://github.com/jenetics/jenetics): Implements genetic/evolutionary algorithms and genetic programming.
- [media: venturebeat.com/ai/how-sakana-ais-new-evolutionary-algorithm-builds-powerful-ai-models-without-expensive-retraining](https://venturebeat.com/ai/how-sakana-ais-new-evolutionary-algorithm-builds-powerful-ai-models-without-expensive-retraining/): Reports a specific evolutionary model-merging method.

[Monthly evidence](SF004_monthly_evidence.csv), [comparison data](comparison_latest.csv), [lag comparison](lag_comparison.csv).

Each version uses its own frozen global percentile bounds. Differences combine source corrections with recalibration and are not the isolated effect of one exclusion. Research misses corrected by aliases remain limited to the acquired topic pool. Missing developer/media coverage remains NULL. Publisher dates were audited where available; current publisher metadata and GDELT detection timestamps remain distinct.
