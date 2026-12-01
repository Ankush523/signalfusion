# Evolutionary algorithms: Research and developer activity diverge; the media lag is fragile

**Provisional Step 24 case study.** Step 23 source-quality findings remain open. November 2024–October 2026; dictionary v1.0.0. Read the [shared methods and limits](README.md).

| Measure | July 2026 | October 2026 |
|---|---:|---:|
| Publications | 23 | 34 |
| Observed PushEvents | 24 | 4 |
| Observed article URLs | 1 | 0 |
| R | 73.49 | 82.21 |
| D | 58.82 | 29.41 |
| M | 18.55 | 0.00 |
| TMI | 50.29 | 37.21 |
| Hype Gap | -47.60 | -55.81 |

October 3-Month TMI Change: **-13.08** points. Component contributions: D -9.80, M -6.18, R +2.91.

![Evolutionary algorithms: monthly scores and sensitivity](SF004_case.png)

Between July and October 2026, publications increase from 23 to 34, but observed PushEvents fall from 24 to four and media matches from one to zero. The developer contribution dominates the fall in TMI. Across 24 months, the observed totals are 549 publications, 614 PushEvents across five repositories, and 26 article URLs. A stronger research score does not translate into synchronized growth in this repository cohort.

The baseline R→D peak occurs at the maximum searched lag of 12 months (r=0.616, 12 pairs), so its location is particularly uncertain. R→M peaks at eight months (r=0.548, 15 pairs); D→M peaks at four (r=0.404, 17 pairs). These are descriptive maxima over a short series, not evidence of a causal research-to-product sequence. All signals were already positive at the window start.

The five confirmed media false positives do not affect this technology. However, GDELT places a [self-parking tutorial](https://trekhleb.dev/blog/2021/self-parking-car-evolution/) in September 2026 even though its publisher dates it to September 2021. Removing that one known-old article moves the R→M peak from eight to ten months (r=0.449, 14 pairs). October TMI and its July-to-October change remain unchanged because September is neither endpoint. Historical TMI and Hype Gap do change.

Thus the recent measured decline survives the tested exclusions, while the claimed exact media lead does not. This is a detection-time series with a demonstrated publisher-date mismatch. The negative Hype Gap describes the score balance and cannot establish that the technology is economically undervalued.

Reviewed source examples (captured in Step 23; topic matches, not causal evidence):

- [Research — https://openalex.org/W4408806422](https://openalex.org/W4408806422): Uses multi-objective genetic programming in ensemble classification.
- [Github — 15365897](https://github.com/jenetics/jenetics): Implements genetic/evolutionary algorithms and genetic programming.
- [Media — venturebeat.com/ai/how-sakana-ais-new-evolutionary-algorithm-builds-powerful-ai-models-without-expensive-retraining](https://venturebeat.com/ai/how-sakana-ais-new-evolutionary-algorithm-builds-powerful-ai-models-without-expensive-retraining/): Reports a specific evolutionary model-merging method.

Reproducible numeric evidence: [SF004_monthly_evidence.csv](SF004_monthly_evidence.csv), [lag scenarios](lag_sensitivity.csv), [monthly sensitivity](sensitivity_monthly.csv).
