# SignalFusion: research-led technology discovery and signal comparison

Final review report, December 1, 2026. Ankush Dutta (ad7822), Madeleine Pelli (mep9253), Rahul Radhakrishna (rr5324).

## Abstract and status

SignalFusion discovers fast-growing OpenAlex topics and compares monthly research output, public developer activity and media attention for a manually narrowed technology cohort. The frozen baseline covers 11 technologies and 24 months, November 2024–October 2026. It contains 264 technology-month rows, of which 242 have complete TMI and 187 have a defined three-month change. Access control systems is the only positive recent mover among six technologies meeting TMI≥30. Multi-agent systems has high measured activity but a slightly negative recent change. These results demonstrate the pipeline and provide exploratory comparisons.

This is a completed review deliverable with **provisional scientific conclusions**. Step 23's assistant review found five incorrect media matches, 13 relevant research exclusions in a spot check, unclear records and temporal anomalies. The active dictionary and score baseline retain those findings for auditability. Independent team validation and source remediation remain open. Steps 25–28 do not convert the baseline into validated causal or predictive evidence.

## 1. Research question and design

Which research-discovered technologies also show developer activity and media attention, and how do their relative momentum and timing differ? The unit of analysis is one technology per complete calendar month. The project compares publications, PushEvents and unique normalized article URLs. It does not measure customers, deployments, commercial value or scientific truth. A negative Hype Gap is not an investment signal.

The pipeline separates Bronze acquisition, Silver source matching, Gold monthly integration, scoring and evaluation. Python and PySpark perform production transforms; Parquet stores analytical layers. SentenceTransformers and ChromaDB propose aliases from representative text, while explicit reviewed rules determine matches. Jupyter remains exploratory. No streaming or orchestration system is required.

## 2. Discovery, cohort and dictionary

Madeleine's eight quarterly primary-topic exports and metadata supply the frozen discovery snapshots. The production transform includes all 4,516 metadata topics, including zero-count groups. It applies Year 1≥50, Year 2≥100, positive annual growth and at least three positive corresponding-quarter count comparisons. Of these topics, 3,406 pass; ranking by annual growth descending, then topic ID for ties, yields the corrected global Top 50. The cohort contains 11 identifiable technologies selected strictly within that Top 50, with all candidate dispositions recorded. These snapshots are reproducible local inputs, not a fresh global API census.

The pinned all-MiniLM-L6-v2 model and persistent Chroma index produced 631 alias proposals from representative source documents. Reviewed dispositions lead to dictionary v1.0.0 with 226 source-scoped rows, including six explicit ambiguous-acronym rejections. Matching preserves source identifiers and logs unmatched/ambiguous records. Qualitative review here means assistant review; independent human approval is not implied.

| Technology ID | Canonical technology |
| --- | --- |
| SF001 | Cellular automata |
| SF002 | Multi-agent systems |
| SF003 | Constraint programming |
| SF004 | Evolutionary algorithms |
| SF013 | Quasicrystalline materials |
| SF014 | AI planning |
| SF015 | Access control systems |
| SF016 | Cognitive computing |
| SF017 | Safety assurance tooling |
| SF018 | Scientific workflow systems |
| SF019 | Mathematical information retrieval |

## 3. Source pipelines and missingness

Research matching retains 5,852 publications from 21,853 candidates, with publication dates and institution provenance. Developer processing uses 47 stable-ID repository mappings and records 15,779 observed PushEvents. The public GH Archive mirror lacks original event IDs, so independent event-ID deduplication over the complete mirrored history is unavailable. Preserved original gap-hour data retain IDs and exclude replaced mirror hours. This limitation survives aggregation.

Rahul's corrected GDELT v1.4 exports contain 5,714 candidates and daily coverage evidence. The active pipeline counts 1,258 technology-specific article matches. URL-level uniqueness does not guarantee distinct editorial stories or eliminate syndication. Blogs, press releases, opinion and sponsored content can qualify. Media month reflects earliest matching GDELT detection inside the selected window, not publisher date or first-ever appearance. A publisher-confirmed 2021 tutorial detected in September 2026 demonstrates the temporal distinction.

June 2025 developer coverage lacks two hours; June/July 2025 media coverage is incomplete. Primary counts remain NULL, with observed lower bounds retained separately. December 2025 optional fork counts also remain NULL because three records are unattributable, while PushEvents remain usable. The full technology-month grid is retained. Missing component values produce missing TMI, Hype Gap and any dependent three-month change. They are never replaced with zero.

## 4. Frozen scoring and timing methods

For each primary metric x, compute x_log=log(1+x). Compute score=100×(x_log−P5)/(P95−P5), clipped to [0,100]. The percentile bounds are global per metric across all selected technologies and the full reference period, using exact continuous linear percentiles over non-NULL counts.

| Component | Primary count | P5 log | P95 log | Known rows |
| --- | --- | --- | --- | --- |
| D | push_events | 0.000000 | 5.472060 | 253 |
| M | unique_articles | 0.000000 | 3.736465 | 242 |
| R | publication_count | 0.000000 | 4.324692 | 264 |

R, D and M represent normalized publications, PushEvents and unique article URLs. TMI=(R+D+M)/3. The 3-Month TMI Change is TMI(t)−TMI(t−3 calendar months). Hype Gap=M−(R+D)/2. Equal weights are the frozen project convention, not empirically learned causal weights. Clipping can conceal large raw-count changes near score 100.

The emerging ranking retains latest-month TMI≥30 and sorts by descending three-month change. Negative movers remain eligible. Lead-lag analysis uses signed Pearson correlations for R→D, R→M and D→M at calendar lags 0–12, with at least eight valid pairs and nonconstant series. Positive lag compares the first signal now with the second later. Ties favor the smallest lag. A negative maximum means no positive association; constant series yield no defined peak. Multiple lag searches, small samples, trends, autocorrelation and boundary maxima limit interpretation. There is no significance or causality claim. Full-window cohort selection and calibration make this retrospective analysis, not leakage-free forecasting.

## 5. Results

### Emerging ranking, October 2026

| Rank | Technology | TMI | 3M Change | R | D | M | Hype Gap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Access control systems | 61.74 | 12.07 | 92.66 | 20.08 | 72.48 | 16.11 |
| 2 | Multi-agent systems | 99.01 | -0.99 | 100.00 | 97.63 | 99.39 | 0.57 |
| 3 | Quasicrystalline materials | 39.52 | -3.62 | 100.00 | 0.00 | 18.55 | -31.45 |
| 4 | Constraint programming | 41.82 | -4.49 | 53.24 | 72.21 | 0.00 | -62.73 |
| 5 | Evolutionary algorithms | 37.21 | -13.08 | 82.21 | 29.41 | 0.00 | -55.81 |
| 6 | Scientific workflow systems | 37.11 | -21.41 | 69.27 | 12.67 | 29.40 | -11.57 |

![emerging ranking](../../outputs/charts/final/step26-20261201/emerging_ranking.png)
Access control systems increases 12.07 TMI points over July–October 2026. Media contributes 9.80 points, research 2.26 and developer activity zero. Multi-agent systems remains near saturation at TMI 99.01 but decreases 0.99 points; its raw publication increase does not raise an already clipped R score. Five remaining technologies fall below TMI 30 and therefore do not enter the emerging ranking.

### Full-cohort time series and Hype Gap

![tmi overview](../../outputs/charts/final/step26-20261201/tmi_overview.png)

![hype gap](../../outputs/charts/final/step26-20261201/hype_gap.png)

| ID | Technology | Technical activity (R+D)/2 | M | Hype Gap |
| --- | --- | --- | --- | --- |
| SF001 | Cellular automata | 43.21 | 0.00 | -43.21 |
| SF002 | Multi-agent systems | 98.81 | 99.39 | 0.57 |
| SF003 | Constraint programming | 62.73 | 0.00 | -62.73 |
| SF004 | Evolutionary algorithms | 55.81 | 0.00 | -55.81 |
| SF013 | Quasicrystalline materials | 50.00 | 18.55 | -31.45 |
| SF014 | AI planning | 41.33 | 0.00 | -41.33 |
| SF015 | Access control systems | 56.37 | 72.48 | 16.11 |
| SF016 | Cognitive computing | 43.04 | 0.00 | -43.04 |
| SF017 | Safety assurance tooling | 37.76 | 0.00 | -37.76 |
| SF018 | Scientific workflow systems | 40.97 | 29.40 | -11.57 |
| SF019 | Mathematical information retrieval | 20.68 | 0.00 | -20.68 |

The diagonal in the scatter plot marks equal media and technical scores. Position relative to it describes a normalized balance only. Low M can reflect matching/source limitations. Individual monthly R/D/M/TMI figures for every technology are in the [figure gallery](../../outputs/charts/final/step26-20261201/README.md).

### Lead-lag results

![lead lag](../../outputs/charts/final/step26-20261201/lead_lag.png)

| ID | Pair | Lag months | Pearson r | Pairs | Interpretation |
| --- | --- | --- | --- | --- | --- |
| SF001 | developer to media | 9 | 0.442 | 14 | positive descriptive peak |
| SF001 | research to developer | 12 | -0.009 | 12 | no positive association |
| SF001 | research to media | 1 | 0.189 | 21 | positive descriptive peak |
| SF002 | developer to media | 12 | -0.157 | 11 | no positive association |
| SF002 | research to developer | 9 | 0.428 | 15 | positive descriptive peak |
| SF002 | research to media | 0 | 0.681 | 22 | contemporaneous peak |
| SF003 | developer to media | 12 | 0.484 | 11 | positive descriptive peak |
| SF003 | research to developer | 12 | 0.305 | 12 | positive descriptive peak |
| SF003 | research to media | 11 | 0.128 | 13 | positive descriptive peak |
| SF004 | developer to media | 4 | 0.404 | 17 | positive descriptive peak |
| SF004 | research to developer | 12 | 0.616 | 12 | positive descriptive peak |
| SF004 | research to media | 8 | 0.548 | 15 | positive descriptive peak |
| SF013 | developer to media | 2 | 0.204 | 19 | positive descriptive peak |
| SF013 | research to developer | 11 | 0.428 | 13 | positive descriptive peak |
| SF013 | research to media | 11 | 0.353 | 13 | positive descriptive peak |
| SF014 | developer to media | 0 | 0.207 | 22 | contemporaneous peak |
| SF014 | research to developer | 11 | 0.206 | 13 | positive descriptive peak |
| SF014 | research to media | 1 | 0.355 | 21 | positive descriptive peak |
| SF015 | developer to media | 9 | 0.552 | 14 | positive descriptive peak |
| SF015 | research to developer | 12 | 0.707 | 12 | positive descriptive peak |
| SF015 | research to media | 0 | 0.454 | 22 | contemporaneous peak |
| SF016 | developer to media | undefined | undefined | — | no valid lag |
| SF016 | research to developer | 0 | 0.579 | 23 | contemporaneous peak |
| SF016 | research to media | undefined | undefined | — | no valid lag |
| SF017 | developer to media | 2 | 0.428 | 19 | positive descriptive peak |
| SF017 | research to developer | 4 | 0.580 | 19 | positive descriptive peak |
| SF017 | research to media | 1 | 0.493 | 21 | positive descriptive peak |
| SF018 | developer to media | 11 | 0.066 | 12 | positive descriptive peak |
| SF018 | research to developer | 10 | -0.221 | 14 | no positive association |
| SF018 | research to media | 3 | 0.719 | 19 | positive descriptive peak |
| SF019 | developer to media | undefined | undefined | — | no valid lag |
| SF019 | research to developer | 10 | 0.524 | 14 | positive descriptive peak |
| SF019 | research to media | undefined | undefined | — | no valid lag |

The selected peaks do not establish one general sequence. For example, scientific workflow systems has no positive R→D relationship even though R→M peaks at three months. Evolutionary algorithms' baseline R→M peak shifts from eight to ten months after excluding one known-old article. Mathematical information retrieval has constant-zero media, making both media-related correlations undefined.

## 6. Matching validation and five case studies

The assistant reviewed 198 queued records. Counted research matches have 52 correct, zero incorrect and three unclear among 55: decided-sample precision is 52/52, while confirmed-correct fraction across all 55 is 94.5%. All 47 repository mappings are supported within the selected cohort. Media has 32 correct, five incorrect and four unclear among 41: decided-sample precision is 32/37=86.5%, while confirmed-correct fraction is 32/41=78.0%. These technology-stratified, unweighted checks do not estimate population accuracy or recall. A separate excluded-research spot check has 13 relevant misses among 55 records, with 14 unclear; it supplies correction leads, not a recall statistic.

- [Multi-agent systems: High activity with a clipped plateau](../../outputs/case_studies/step24-20261201/SF002_multi_agent_systems.md). October TMI 99.01, three-month change -0.99.
- [Evolutionary algorithms: Research/developer divergence and a fragile lag](../../outputs/case_studies/step24-20261201/SF004_evolutionary_algorithms.md). October TMI 37.21, three-month change -13.08.
- [Access control systems: Media-led recent momentum](../../outputs/case_studies/step24-20261201/SF015_access_control_systems.md). October TMI 61.74, three-month change +12.07.
- [Scientific workflow systems: A decline that survives confirmed media exclusions](../../outputs/case_studies/step24-20261201/SF018_scientific_workflow_systems.md). October TMI 37.11, three-month change -21.41.
- [Mathematical information retrieval: Sparse cross-source coverage](../../outputs/case_studies/step24-20261201/SF019_mathematical_information_retrieval.md). October TMI 13.79, three-month change +5.34.

Case-study sensitivity removes the five confirmed media false positives, then also one publisher-confirmed old tutorial. These counterfactuals preserve NULLs and fixed baseline bounds; hypothetical M-bound refits remain identical. Workflow systems' change becomes −19.42 rather than −21.41 because its July comparator changes, while October TMI remains 37.11. The other three cases are unchanged by these particular exclusions. The research misses and unclear media records remain unresolved. None of these diagnostics modifies the active baseline or substitutes for fresh independent validation.

## 7. Spark / Parquet experiment

The experiment processes one and then three actual GH Archive hours, containing 197,569 and 545,401 records. It never replicates rows. Each layout stores the same eight-column projection: event ID/type, repository ID/name, actor ID, timestamp, month and source. The comparison is uncompressed CSV versus Snappy Parquet, unpartitioned and partitioned by month. It is not a full-JSON versus projection size comparison. The three raw gzip inputs total 247.45 MiB.

Environment: Spark 3.5.8, Python 3.12.14, arm64, local[2], four shuffle partitions, adaptive execution disabled. Each layout/query receives one warmup and three measured trials in deterministic shuffled order. Queries aggregate event counts and distinct repositories by month/type, either over all months or selecting November 2024. Dataset reads and query planning occur inside the timed interval; startup/conversion are separate. The OS filesystem cache is not flushed. One-vs-three input hours is a bounded local scaling experiment, not a cluster throughput demonstration.

| Scale | Layout | Records | Data MiB | Files | Write seconds |
| --- | --- | --- | --- | --- | --- |
| one_hour | csv | 197,569 | 21.00 | 1 | 0.320 |
| one_hour | parquet | 197,569 | 5.46 | 1 | 0.670 |
| one_hour | partitioned_parquet | 197,569 | 5.46 | 1 | 0.447 |
| three_hours | csv | 545,401 | 58.36 | 3 | 0.288 |
| three_hours | parquet | 545,401 | 16.12 | 3 | 0.439 |
| three_hours | partitioned_parquet | 545,401 | 16.12 | 3 | 0.662 |

![benchmark storage](../../outputs/charts/final/step26-20261201/benchmark_storage.png)

| Scale | Layout | Query | Median s | Range s | Input MiB | Stages | Shuffle write MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| one_hour | csv | full_scan | 0.161 | 0.161–0.177 | 21.234 | 3 | 1.789 |
| one_hour | csv | selective_month | 0.164 | 0.153–0.186 | 21.234 | 3 | 1.789 |
| one_hour | parquet | full_scan | 0.165 | 0.150–0.182 | 1.162 | 4 | 1.690 |
| one_hour | parquet | selective_month | 0.180 | 0.158–0.186 | 1.168 | 4 | 1.690 |
| one_hour | partitioned_parquet | full_scan | 0.190 | 0.160–0.198 | 1.157 | 4 | 1.690 |
| one_hour | partitioned_parquet | selective_month | 0.182 | 0.167–0.185 | 1.157 | 4 | 1.690 |
| three_hours | csv | full_scan | 0.354 | 0.351–0.372 | 58.818 | 3 | 5.022 |
| three_hours | csv | selective_month | 0.222 | 0.215–0.229 | 58.818 | 3 | 1.690 |
| three_hours | parquet | full_scan | 0.209 | 0.208–0.226 | 3.266 | 4 | 5.022 |
| three_hours | parquet | selective_month | 0.131 | 0.131–0.146 | 1.179 | 4 | 1.690 |
| three_hours | partitioned_parquet | full_scan | 0.237 | 0.233–0.253 | 3.249 | 4 | 5.022 |
| three_hours | partitioned_parquet | selective_month | 0.147 | 0.147–0.166 | 1.157 | 4 | 1.690 |

![benchmark runtime](../../outputs/charts/final/step26-20261201/benchmark_runtime.png)

For 545,401 records, unpartitioned Parquet reduces data-file storage by 72.4% and runs the full-scan query 1.69× as fast as CSV in this run. Column pruning and compressed columnar storage reduce measured input bytes. The selective unpartitioned Parquet scan also reads far less than its full scan, consistent with filtering/row-group statistics. The partitioned plan explicitly contains partition filters, but it is slower here than unpartitioned Parquet for both larger queries. Listing/planning overhead and small files can outweigh pruning benefits at this scale. The one-hour case has no partition selectivity and CSV is slightly faster on its full scan. The evidence supports Parquet for storage and larger reads, and supports evaluating partition granularity against actual workloads rather than claiming universal speedups.

Spark listener task metrics supply input bytes, submitted/executed stage counts, tasks and shuffle bytes for each measured job group. These counters are not physical disk I/O, and metadata read jobs can add stages. Full scans require shuffles for grouping and distinct repositories in every layout. Query-result digests agree across layouts and repetitions, and exceptAll round trips verify the record multiset in every layout. Write timings are single observations after source materialization and should not be interpreted as repeated throughput estimates. Storage sizes exclude sidecars and event logs. Source hashes, query plans, trial order and all 36 trials are preserved; full event logs and generated datasets remain in the local ignored cache. Earlier socket/schema-failed attempts are explicitly incomplete and excluded from the measured run.

## 8. Reproduction and provenance

The current baseline pointer is [active_pipeline.json](../../outputs/handoff/active_pipeline.json). Exact discovery/source reproduction is documented in [Steps 1–12](../steps_1_12.md), integration in [Step 14](../step_14_integration.md), and frozen analytical reproduction in [Steps 15–22](../steps_15_22.md). Local Python/Java dependencies are pinned in requirements.lock. Install the analysis extra for Matplotlib. Original acquisition or model downloads require network access, but this report uses existing local snapshots and makes no new paid queries.

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m signalfusion.evaluation.spark_benchmark --config config/benchmark.yml
.venv/bin/python -m signalfusion.evaluation.final_charts --config config/final_outputs.yml
.venv/bin/python -m signalfusion.evaluation.final_report --config config/final_outputs.yml
```

For a new benchmark, set new output/dataset paths in a copied config under config/ first. For a new chart/report run, set new chart/handoff paths and new report/presentation filenames in a copied final-output config. Generators refuse to overwrite run directories. Browser presentation controls support arrow keys, a slide selector, speaker notes and printing. Its HTML embeds the figures and needs no external assets or network. The Markdown and HTML report use repository-relative figure links and travel with the repository.

## 9. Conclusions and remaining scientific work

The implementation delivers a reproducible multi-source comparison, explicit missingness, frozen formulas and code-generated reporting. The local storage experiment measures practical Parquet benefits while exposing the limits of partitioning at modest scale. The analytical baseline supports exploratory differences in activity, not a causal technology lifecycle or an investment recommendation.

Before definitive interpretation, the team must adjudicate and version corrections for the five media errors, research terminology misses, unclear scope cases and publisher/detection-date discrepancies, rebuild affected source and downstream tables, and conduct independent review. Current source gaps, mirror event-ID limitations, retrospective repository selection, full-window calibration and sparse series must remain in the report even after corrections. Final report/presentation artifacts exist, but the broader scientific definition of done is still conditional on those review gates.

## Evidence index

- [Discovery and shortlist record](../steps_1_12.md).
- [Analytical methods and verification](../steps_15_22.md).
- [Assistant source review](../../outputs/tables/validation/step23-20261201/REPORT.md).
- [Case-study methods and source citations](../../outputs/case_studies/step24-20261201/README.md).
- [Benchmark trial evidence](../../outputs/tables/benchmark/step25-20261201/trials.csv).
- [Benchmark storage evidence](../../outputs/tables/benchmark/step25-20261201/storage.csv).
- [Benchmark listener metadata and checksums](../../outputs/tables/benchmark/step25-20261201/run.json).
- [Final figure manifest](../../outputs/charts/final/step26-20261201/manifest.json).
