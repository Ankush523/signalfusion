# Step 24 — five provisional case studies

The requested 3–5 case studies are produced, with monthly charts, source examples, quantified interpretations, and sensitivity checks. They remain **provisional** because Step 23 found confirmed matching errors, unclear records, research misses, and timing anomalies. This package does not claim those findings have been remediated or independently reviewed.

| Case | Main interpretation | October TMI | 3-Month TMI Change |
|---|---|---:|---:|
| [Multi-agent systems](SF002_multi_agent_systems.md) | High activity with a plateau in the clipped index | 99.01 | -0.99 |
| [Evolutionary algorithms](SF004_evolutionary_algorithms.md) | Research and developer activity diverge; the media lag is fragile | 37.21 | -13.08 |
| [Access control systems](SF015_access_control_systems.md) | Recent momentum is primarily media-led | 61.74 | +12.07 |
| [Scientific workflow systems](SF018_scientific_workflow_systems.md) | A recent decline survives correction of two media errors | 37.11 | -21.41 |
| [Mathematical information retrieval](SF019_mathematical_information_retrieval.md) | Sparse coverage limits the conclusions | 13.79 | +5.34 |

These cases deliberately contrast high activity, divergent signals, recent positive momentum, sensitivity to matching errors, and sparse coverage. They are illustrative selections, not a representative or randomly sampled evaluation of all 11 technologies.

## Shared methods and limits

The baseline is `momentum-20261201-v2`, joined from `strict-media-v1.4-20261201` and the GDELT v1.4 export. All cases use the frozen dictionary v1.0.0 and November 2024–October 2026. R/D/M use log1p and exact global P5/P95 bounds across all 11 selected technologies, clipped to [0,100]. TMI is their unweighted mean, its three-month change uses the exact calendar offset, and Hype Gap is M−(R+D)/2. Component contributions to the three-month TMI change are each score change divided by three. Scores near 100 can conceal large raw-count changes.

June 2025 developer coverage and June/July 2025 media coverage are incomplete. Primary counts and composite scores remain NULL where required; gray chart bands mark these months. Each case has 22 known TMI months. Whole-window PushEvent/article totals are **observed lower bounds under the pipeline**, not estimates of missing coverage, and are not guarantees that each retained record is relevant. Research totals count matched publications, not every publication in the source topic. URL deduplication is not a semantic deduplication of syndicated content. GH Archive source event-ID deduplication is not independently guaranteed by this case-study step.

Repositories are a fixed, retrospectively selected public cohort. PushEvents are activity proxies, not users, deployments, commits, or adoption. Media includes blogs, press releases, opinion and sponsored material; matches are not uniformly independent journalism. Media month is the earliest matched GDELT detection **within the selected window**, not publisher date or first-ever appearance. One confirmed 2021 article illustrates the distinction. Case narratives therefore avoid treating detection chronology as actual publication chronology.

Lead-lag analysis pairs normalized component scores at calendar lags 0–12, with at least eight complete pairs and nonconstant series. Positive lag means the first signal is compared with the second later. Tables report the maximum **signed** Pearson correlation, breaking ties toward the smaller lag. An all-negative search has no positive association; constant series have no defined lag. Boundary maxima, small samples, trends, clipping and trying 13 lags make these exploratory results unstable. No significance, causality or predictive generalization is claimed. Selection and calibration use the full retrospective window, not a historical training-only window. Signals already positive at the window start cannot establish their original order of emergence.

## Sensitivity protocol

Three scenarios are compared without changing the active dictionary, source tables or scores:

1. Baseline: stored analytics, independently reconstructed and numerically compared.
2. Remove the five confirmed media false positives identified in Step 23, using technology+normalized URL keys.
3. Also remove one evolutionary-algorithm tutorial whose publisher confirms a 2021 date but GDELT assigned September 2026. This is not a full publisher-date correction.

Scenarios rebuild media monthly counts across all 11 technologies, preserve coverage NULLs and use the fixed baseline bounds. Hypothetical exact M-bound refits were also checked: both remain P5=0 and P95=3.736464740704415. The research/developer inputs remain fixed. The 13 relevant excluded research records and four unclear media records are not automatically reclassified. These targeted checks are not fresh holdout validation and do not resolve all matching errors.

The main sensitivity findings are evolutionary algorithms’ R→M peak shifting from eight to ten months after removing one old article, and workflow systems’ three-month change shifting from −21.41 to −19.42 while remaining negative. Other cases are unchanged by these particular exclusions.

## Evidence and reproduction

- Per-case Markdown, PNG and monthly baseline CSV files: linked above.
- [Latest sensitivity](sensitivity_latest.csv): 15 rows, five cases × three scenarios.
- [Monthly sensitivity](sensitivity_monthly.csv): 360 rows, five × 24 × three.
- [Lag sensitivity](lag_sensitivity.csv): 45 summaries, five × three pairs × three scenarios.
- [Facts](case_facts.json), [protocol](sensitivity_protocol.json), [reviewed source citations](cited_evidence.csv), [input/artifact checksums](run.json), [completion checks](completion.json).
- Step 23 review: [REPORT.md](../../tables/validation/step23-20261201/REPORT.md). Review queues and ambiguous decisions remain available there.

Reproduce numeric evidence/plots with `.venv/bin/python -m signalfusion.evaluation.case_studies --config config/case_studies.yml`. Set `output` in a copied config under `config/` to a new directory first; the generator deliberately refuses to overwrite a run. Written interpretations and cited examples are reviewed report content, not automatically generated by that command. Output paths are resolved from the repository root via the configuration location. Matplotlib is supplied by the project's `analysis` extra. Tests cover technology-specific exclusions, unknown/calendar-offset preservation and constant-series lag handling.

Step 25 is the Spark runtime/Parquet/partitioning benchmark. Source remediation and independent team validation remain prerequisites for definitive scientific conclusions in the final report.
