# Mathematical information retrieval

Corrected baseline; independent team review pending. Period 2024-11–2026-10.

![Monthly scores and version comparison](SF019_case.png)

Sparse research and constant-zero matched media limit inference. Undefined media correlations stay undefined. Zero matched news does not establish no attention; MathSearch GitHub activity also includes Gerrit mirroring.

| Measure | Current corrected | Previous v1.0.0 |
|---|---:|---:|
| October publications | 1 | 1 |
| October observed PushEvents | 3 | 3 |
| October article URLs | 0 | 0 |
| R | 15.05 | 16.03 |
| D | 25.33 | 25.33 |
| M | 0.00 | 0.00 |
| TMI | 13.46 | 13.79 |
| 3-Month TMI Change | 5.02 | 5.34 |
| Hype Gap | -20.19 | -20.68 |

Whole-window observed totals: 13 matched publications, 230 PushEvents in 4 repositories, and 0 article URLs. Developer/media totals retain source gaps and are lower bounds under this matching policy.

July-to-October TMI contributions: R +5.02, D +0.00, M +0.00 index points.

| Signal pair | Current lag | Current r | Pairs | Previous lag |
|---|---:|---:|---:|---:|
| research to developer | 10 | 0.524 | 14 | 10 |
| research to media | undefined | undefined | — | undefined |
| developer to media | undefined | undefined | — | undefined |

A negative maximum means no positive association. Lags are descriptive, not causal or significance-tested. Signals already present at the first month cannot establish their original order of appearance.

Reviewed source examples:

- [research: https://openalex.org/W7155056609](https://openalex.org/W7155056609): Builds a semantic retrieval engine specifically for mathematical statements.
- [github: 6495461](https://github.com/wikimedia/mediawiki-extensions-MathSearch): Primary repository localization confirms integration of a mathematical search engine and equation-query features; GitHub activity includes Gerrit mirroring.

[Monthly evidence](SF019_monthly_evidence.csv), [comparison data](comparison_latest.csv), [lag comparison](lag_comparison.csv).

Each version uses its own frozen global percentile bounds. Differences combine source corrections with recalibration and are not the isolated effect of one exclusion. Research misses corrected by aliases remain limited to the acquired topic pool. Missing developer/media coverage remains NULL. Publisher dates were audited where available; current publisher metadata and GDELT detection timestamps remain distinct.
