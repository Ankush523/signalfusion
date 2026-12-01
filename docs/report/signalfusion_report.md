# SignalFusion: research-led technology discovery and signal comparison

Corrected final review report, December 1, 2026. Ankush Dutta (ad7822), Madeleine Pelli (mep9253), Rahul Radhakrishna (rr5324).

Corrected baseline 1.1.1; independent team review deferred to Ankush. Presentation browser/print verification is also deferred at his request.

## Abstract

The pipeline discovers growing OpenAlex topics, narrows the corrected global Top 50 to 11 technologies, and compares research, public developer and media activity over 24 complete calendar months (2024-11–2026-10). The corrected baseline contains 6,821 matched publications, 15,779 observed PushEvents in 47 fixed public repositories, and 1,187 technology-specific article URL matches. It retains all 264 technology-month rows, with 242 complete TMI values and 187 defined three-month changes. 7 technologies meet TMI≥30 and 2 have positive current three-month change.

Known matching, genre, scope and timing findings have been operationally resolved through versioned alias/rule changes, exclusions and explicit quarantine. This does not certify every source record or replace independent review. Publisher metadata is unavailable for part of the media corpus; archive gaps and retrospective selection remain material limits.

## 1. Original question and what the evidence can answer

**Can sustained growth in academic research identify emerging technologies before similar acceleration appears in developer activity and mainstream media coverage?**

The implementation tests this question with the specified descriptive lag correlations and contrasting case studies. It finds technology-specific associations rather than a universal sequence. The 24-month retrospective window, cohort selection using that same window, fixed current repository mappings, source gaps and multiple lag searches do not establish reliable early prediction. A positive lag maximum is an exploratory association, not causal evidence or an out-of-sample success rate.

Media operationalization is GDELT-captured news and technology editorial/press coverage. It includes trade sites, technical blogs and press releases, and is broader than strictly mainstream independent journalism. Aggregation-link pages, demos, events, market/vendor reports and unsupported generic mentions are excluded. Conclusions must use this actual scope. A strictly mainstream-editorial-only claim is not established by these inputs.

## 2. Discovery, scope and architecture

All 4,516 metadata topics enter the eight-quarter discovery grid, including zero-count topic/quarter groups. The frozen filters require Year 1≥50, Year 2≥100, positive annual growth and at least three positive corresponding-quarter comparisons. Of these, 3,406 pass. Annual growth descending and topic-ID tie-breaking yield the corrected global Top 50. Every candidate has a recorded inclusion/exclusion rationale; all 11 selected technologies have rank≤50. Madeleine’s complete-quarter exports are frozen contributor snapshots, not an independently refreshed global API census.

Production Python/PySpark modules separate acquisition, canonical matching, monthly aggregation, Gold integration, scoring and evaluation. Bronze stores source evidence, Silver stores matched/unmatched records and Gold uses Parquet. Jupyter remains exploratory. No Kafka, Airflow or streaming dependency enters the MVP.

The pinned MiniLM SentenceTransformer and persistent Chroma index generated 631 reviewed proposals from representative text. Vector distance proposes aliases and never sets counts or scores. Dictionary 1.1.1 inherits the validated cohort and GitHub/media aliases, adds 16 contextual research phrases and freezes the new eligibility/genre decisions. Prior dictionary versions and analytical outputs remain preserved. Independent human approval is not claimed.

| ID | Canonical technology |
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

## 3. Step 23 corrections and source quality

All five original media false positives are no longer counted, and all 13 confirmed research misses now match through contextual aliases. The original 17 unclear research records and four unclear media records are excluded from primary counts or quarantined, with their uncertainty preserved rather than relabelled as irrelevant. Broader checks recover 1,009 research matches and remove 40 previously counted records, for a net increase of 969. Media eligibility/timing corrections remove 71 previously counted URL matches.

The semantic corrections cover Life-like automata, multilingual multi-agent/evolutionary terms, SAT/pseudo-Boolean solving, task planning, authorization enforcement and exocortex architectures. Ambiguous expansions require separate contextual evidence. A historical AUTOMATA work matches the official 2016 conference abstract and is excluded from the present publication window. Explicit presentations, workshop/session invitations, preregistrations and peer-review artifacts do not count merely because OpenAlex labels them article/preprint. Generic safety services, hardware safety, scientific-AI applications and unsupported provenance mentions cannot stand in for the narrowed software technologies.

The additional 85-record assistant review precedes the final corrections. Its denominators are retained below; it was used to refine the rules, so it is **not an independent post-correction holdout or population accuracy estimate**. All 14 records judged incorrect or unclear in that sample are no longer in primary counts. The original 198-record review remains preserved with its original labels and denominators.

| Additional sample | Reviewed | Correct | Incorrect | Unclear | Precision among decided | Correct/all |
| --- | --- | --- | --- | --- | --- | --- |
| research | 55 | 45 | 4 | 6 | 91.8% | 81.8% |
| media | 30 | 26 | 3 | 1 | 89.7% | 86.7% |

Publisher metadata was checked for all 1,220 URLs counted at the first correction pass. A date or consistent publication month is available for 750 (61.5%). The rest remain explicitly unavailable/unsupported, including blocked pages. Raw HTML hashes and extraction evidence are saved. Page-level publication tags and article JSON-LD take priority over sidebar dates; same-month timezone differences do not require inventing a day. Known pre-window articles are excluded, and publisher dates later than their assigned detection month are quarantined.

| Publisher-date outcome | URLs |
| --- | --- |
| consistent_publisher_month | 20 |
| fetch_unresolved | 22 |
| http_unavailable | 257 |
| no_supported_publication_metadata | 191 |
| verified_metadata | 730 |

Media month remains the earliest matched GDELT observation within the window. The correction does not fabricate publication dates, move old evidence into an invented month, or claim first-ever discovery. Current publisher metadata may reflect later edits, so timing conflicts are quarantined and logged rather than backfilled. Content relevance, publication genre and temporal fidelity are separate checks. The record-level [remediation report](../../outputs/tables/remediation/step23-20261201-v1_1/REPORT.md) and [change ledger](../../outputs/tables/remediation/step23-20261201-v1_1/media_changes.csv) preserve every action.

## 4. Monthly tables, coverage and provenance

Research candidates and all non-matches retain source IDs, titles/abstracts, type, acquisition file, observed metadata date and review rationale. Publication/institution aggregation independently reconciles with the prepared records. Developer metrics keep stable repository-ID mappings and archive-hour coverage. Its source mirror lacks original event IDs, so full mirrored-history event-ID deduplication remains unverified; preserved replacement-hour records retain IDs. Media deduplicates normalized URLs per technology, which does not deduplicate all syndications or prove every source is independent.

June 2025 developer coverage lacks two hours; June/July 2025 media coverage is incomplete. Primary counts stay NULL and observed lower bounds remain separate. December 2025 optional ForkEvent counts also remain NULL because three records cannot be attributed; PushEvents stay usable. Zero means known absence in a covered month, never missing acquisition. The complete technology×month grid preserves 264 unique keys.

## 5. Frozen scores and numerical verification

For each source’s primary count x, x_log=log(1+x), then score=clip(100×(x_log−P5)/(P95−P5),0,100). Bounds are global per metric across all selected technologies and months, using exact continuous linear percentiles over non-NULL counts. Each corrected dataset has newly frozen bounds; historical versions retain theirs.

| Component | Count | P5 log | P95 log | Known rows |
| --- | --- | --- | --- | --- |
| D | push_events | 0.000000 | 5.472060 | 253 |
| M | unique_articles | 0.000000 | 3.712337 | 242 |
| R | publication_count | 0.000000 | 4.604347 | 264 |

R represents publications, D PushEvents and M unique article URLs. TMI=(R+D+M)/3. The 3-Month TMI Change is TMI(t)−TMI(t−3 calendar months). Hype Gap=M−(R+D)/2. Unknown components propagate into composites. Equal weights and clipping are frozen project conventions; near-100 scores can conceal raw-count changes. Full-window calibration is retrospective and is never described as leakage-free forecasting.

An independent Python replay verifies all 264 feature rows, 2,081 numerical values and 429 lag correlations against the Spark outputs, with maximum absolute difference 1.4210854715202004e-14. Verified Parquet round trips preserve the saved row multisets.

## 6. Corrected results

### Emerging ranking

The latest-month threshold is TMI≥30. Eligible technologies are ordered by descending three-month change, including negative movers.

| Rank | Technology | TMI | 3M Change | R | D | M | Hype Gap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Access control systems | 64.34 | 11.94 | 100.00 | 20.08 | 72.95 | 12.91 |
| 2 | Constraint programming | 50.01 | 0.21 | 77.83 | 72.21 | 0.00 | -75.02 |
| 3 | Multi-agent systems | 99.00 | -1.00 | 100.00 | 97.63 | 99.37 | 0.55 |
| 4 | AI planning | 30.73 | -4.15 | 62.77 | 29.41 | 0.00 | -46.09 |
| 5 | Quasicrystalline materials | 33.33 | -9.86 | 100.00 | 0.00 | 0.00 | -50.00 |
| 6 | Evolutionary algorithms | 35.75 | -13.09 | 77.83 | 29.41 | 0.00 | -53.62 |
| 7 | Scientific workflow systems | 35.77 | -16.75 | 65.06 | 12.67 | 29.59 | -9.27 |

![emerging ranking](../../outputs/charts/final/step26-remediated-20261201/emerging_ranking.png)

Positive eligible movers are Access control systems (+11.94), Constraint programming (+0.21). A small positive change is not proof of statistically reliable acceleration. Current TMI and recent change answer different questions; mature/high-activity technologies can have a flat or negative change.

### Monthly signals and Hype Gap

![tmi overview](../../outputs/charts/final/step26-remediated-20261201/tmi_overview.png)

![hype gap](../../outputs/charts/final/step26-remediated-20261201/hype_gap.png)

| ID | Technology | Technical activity (R+D)/2 | M | Hype Gap |
| --- | --- | --- | --- | --- |
| SF001 | Cellular automata | 40.84 | 0.00 | -40.84 |
| SF002 | Multi-agent systems | 98.81 | 99.37 | 0.55 |
| SF003 | Constraint programming | 75.02 | 0.00 | -75.02 |
| SF004 | Evolutionary algorithms | 53.62 | 0.00 | -53.62 |
| SF013 | Quasicrystalline materials | 50.00 | 0.00 | -50.00 |
| SF014 | AI planning | 46.09 | 0.00 | -46.09 |
| SF015 | Access control systems | 60.04 | 72.95 | 12.91 |
| SF016 | Cognitive computing | 41.58 | 0.00 | -41.58 |
| SF017 | Safety assurance tooling | 33.90 | 0.00 | -33.90 |
| SF018 | Scientific workflow systems | 38.87 | 29.59 | -9.27 |
| SF019 | Mathematical information retrieval | 20.19 | 0.00 | -20.19 |

The scatter diagonal marks equal media and technical scores. Hype Gap describes relative normalized attention; it does not establish irrational hype, commercial adoption or economic undervaluation. Zero/sparse matched media can reflect coverage and naming limits. [Individual R/D/M/TMI plots for every technology](../../outputs/charts/final/step26-remediated-20261201/README.md) accompany the overview.

### Lead-lag results

Each pair uses calendar lags 0–12 and at least eight complete pairs. Positive lag compares the first signal now with the second later. The reported peak is the maximum signed Pearson correlation, with ties favoring the smaller lag. Negative maxima mean no positive association, and constant series have no defined lag.

![lead lag](../../outputs/charts/final/step26-remediated-20261201/lead_lag.png)

| ID | Pair | Lag months | r | Pairs | Status |
| --- | --- | --- | --- | --- | --- |
| SF001 | developer to media | 7 | 0.44 | 14 | positive descriptive peak |
| SF001 | research to developer | 12 | 0.02 | 12 | positive descriptive peak |
| SF001 | research to media | 9 | 0.14 | 15 | positive descriptive peak |
| SF002 | developer to media | 12 | -0.15 | 11 | no positive association |
| SF002 | research to developer | 9 | 0.35 | 15 | positive descriptive peak |
| SF002 | research to media | 0 | 0.67 | 22 | contemporaneous peak |
| SF003 | developer to media | 2 | 0.46 | 19 | positive descriptive peak |
| SF003 | research to developer | 12 | 0.28 | 12 | positive descriptive peak |
| SF003 | research to media | 9 | 0.13 | 15 | positive descriptive peak |
| SF004 | developer to media | 4 | 0.40 | 17 | positive descriptive peak |
| SF004 | research to developer | 12 | 0.62 | 12 | positive descriptive peak |
| SF004 | research to media | 10 | 0.45 | 14 | positive descriptive peak |
| SF013 | developer to media | 2 | 0.17 | 19 | positive descriptive peak |
| SF013 | research to developer | 11 | 0.40 | 13 | positive descriptive peak |
| SF013 | research to media | 12 | 0.29 | 12 | positive descriptive peak |
| SF014 | developer to media | 0 | 0.21 | 22 | contemporaneous peak |
| SF014 | research to developer | 11 | 0.19 | 13 | positive descriptive peak |
| SF014 | research to media | 5 | 0.48 | 17 | positive descriptive peak |
| SF015 | developer to media | 9 | 0.55 | 14 | positive descriptive peak |
| SF015 | research to developer | 12 | 0.69 | 12 | positive descriptive peak |
| SF015 | research to media | 0 | 0.46 | 22 | contemporaneous peak |
| SF016 | developer to media | undefined | undefined | — | no valid lag |
| SF016 | research to developer | 0 | 0.57 | 23 | contemporaneous peak |
| SF016 | research to media | undefined | undefined | — | no valid lag |
| SF017 | developer to media | 4 | 0.42 | 17 | positive descriptive peak |
| SF017 | research to developer | 4 | 0.64 | 19 | positive descriptive peak |
| SF017 | research to media | 8 | 0.64 | 15 | positive descriptive peak |
| SF018 | developer to media | 11 | -0.21 | 12 | no positive association |
| SF018 | research to developer | 10 | -0.18 | 14 | no positive association |
| SF018 | research to media | 3 | 0.60 | 19 | positive descriptive peak |
| SF019 | developer to media | undefined | undefined | — | no valid lag |
| SF019 | research to developer | 10 | 0.52 | 14 | positive descriptive peak |
| SF019 | research to media | undefined | undefined | — | no valid lag |

There is no universal research→developer→media chain. Short series, trends, autocorrelation, saturation, pairwise deletion, boundary maxima and trying 13 lags limit inference. No significance test, causality or validated early-detection performance is claimed. Signals already present in November 2024 cannot establish their earlier order of emergence.

## 7. Five regenerated case studies

All five cases have current monthly evidence, R/D/M/TMI/change/Hype Gap charts, source examples and a previous-version comparison. Each version uses its own frozen bounds, so differences combine source corrections with recalibration. They are not the isolated effect of one exclusion.

| Case | Current TMI | 3M Change | Hype Gap |
| --- | --- | --- | --- |
| [Multi-agent systems](../../outputs/case_studies/step24-remediated-20261201/SF002_case.md) | 99.00 | -1.00 | 0.55 |
| [Evolutionary algorithms](../../outputs/case_studies/step24-remediated-20261201/SF004_case.md) | 35.75 | -13.09 | -53.62 |
| [Access control systems](../../outputs/case_studies/step24-remediated-20261201/SF015_case.md) | 64.34 | 11.94 | 12.91 |
| [Scientific workflow systems](../../outputs/case_studies/step24-remediated-20261201/SF018_case.md) | 35.77 | -16.75 | -9.27 |
| [Mathematical information retrieval](../../outputs/case_studies/step24-remediated-20261201/SF019_case.md) | 13.46 | 5.02 | -20.19 |

Multi-agent systems illustrates saturation; evolutionary algorithms illustrates divergence and timing sensitivity; access control illustrates source contributions to positive recent momentum; workflow systems illustrates how correcting the earlier comparator affects recent change; mathematical information retrieval illustrates sparse media and mirror-activity limits. These are deliberate contrasts, not a representative sample of all technologies.

## 8. Spark / Parquet experiment

The benchmark remains valid because its raw GH Archive inputs did not change. It uses 197,569 events from one real hour and 545,401 events from three real hours, with no replication. Every layout contains the same eight-column projection: event ID/type, repository ID/name, actor ID, timestamp, month and source. The experiment compares uncompressed CSV, unpartitioned Snappy Parquet and month-partitioned Snappy Parquet. It does not compare full raw JSON size against a smaller projection.

Spark 3.5.8 runs local[2] with four shuffle partitions and adaptive execution disabled. Each size/layout/query has one warmup and three measured trials in deterministic shuffled order: 36 measured queries total. Queries count events and distinct repositories by month/type, either full scan or November 2024 selective scan. Timings include read planning and execution, exclude Spark startup/conversion, and do not flush filesystem caches. Writes are separate single observations after source materialization.

| Scale | Layout | Rows | Data MiB | Files | Write s |
| --- | --- | --- | --- | --- | --- |
| one_hour | csv | 197,569 | 21.00 | 1 | 0.320 |
| one_hour | parquet | 197,569 | 5.46 | 1 | 0.670 |
| one_hour | partitioned_parquet | 197,569 | 5.46 | 1 | 0.447 |
| three_hours | csv | 545,401 | 58.36 | 3 | 0.288 |
| three_hours | parquet | 545,401 | 16.12 | 3 | 0.439 |
| three_hours | partitioned_parquet | 545,401 | 16.12 | 3 | 0.662 |

![benchmark storage](../../outputs/charts/final/step26-remediated-20261201/benchmark_storage.png)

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

![benchmark runtime](../../outputs/charts/final/step26-remediated-20261201/benchmark_runtime.png)

At the larger size, unpartitioned Parquet uses 72.4% less data-file storage and its full scan is 1.69× as fast as CSV in this run. Month partitioning is slower than unpartitioned Parquet here, and the one-hour CSV full scan is slightly faster. Compressed columnar reads and pruning reduce task input bytes; listing/planning overhead and small files can outweigh partitioning benefits at modest scale.

All six storage round trips preserve the record multiset and all query-result digests agree across layouts/trials. Spark listener metrics retain input bytes, stages/tasks and shuffle reads/writes by job group, with plans and trial orders. Task input bytes are not physical disk reads. Storage excludes sidecars/event logs. This is a bounded local scaling experiment, not evidence of cluster throughput.

## 9. Exact-plan audit and completion boundary

The [28-step audit](../../outputs/tables/remediation/step23-20261201-v1_1/PROJECT_AUDIT.md) checks the exact build order, equation/storage evidence, source provenance, canonical scope, validation and final outputs. The original research question stays unchanged. The engineering deliverables implement the planned retrospective method; they do not guarantee a positive or predictive answer.

Known source-review findings are operationally closed: confirmed errors are excluded, supported misses recovered, and uncertain records quarantined from primary counts. Remaining limits are not silently erased: incomplete archive/media periods, unverified original event-ID deduplication in the mirror, unavailable publisher dates, broader-than-mainstream media mix, current source metadata, sparse series and retrospective selection/calibration. Independent team review and presentation browser/print verification remain explicitly deferred to Ankush.

## 10. Reproduction

Reuse frozen source snapshots and publisher-date evidence for deterministic rebuilds. Re-polling live pages creates a new audit and must not silently alter the frozen correction version. Use copied configs under config/ with new output/run names to preserve completed runs. The narrative is generated from current tables, and the report generator checks input/figure checksums. The presentation retains the approved HTML design, inline SVG figures, native text/tables, notes and citations. Arrow keys navigate, N toggles notes and P opens printing.

```sh
.venv/bin/python -m signalfusion.cli --config config/research.yml research-monthly --acquisition data/bronze/openalex/research/strict-20261124 --run research-reproduction
.venv/bin/python -m signalfusion.transform.media_monthly_v1_1 --config config/media_v1_6.yml --run media-reproduction --candidates data/bronze/gdelt/gdelt-v1.4-20261201/raw/candidates.csv --daily-coverage data/bronze/gdelt/gdelt-v1.4-20261201/raw/daily_coverage.csv
# Point a copied integration config to those source runs.
.venv/bin/python -m signalfusion.transform.build_gold --config config/integration.yml --run integration-reproduction
# Point a copied analytics config to the new integration run.
.venv/bin/python -m signalfusion.scoring.pipeline --config config/analytics.yml --run analytics-reproduction
.venv/bin/python -m signalfusion.evaluation.verify_analytics --analysis outputs/tables/analytics/remediated-final-20261201 --integration outputs/tables/integration/remediated-final-20261201
.venv/bin/python -m signalfusion.evaluation.case_studies --config config/case_studies.yml
.venv/bin/python -m signalfusion.evaluation.final_charts --config config/final_outputs.yml
.venv/bin/python -m signalfusion.evaluation.final_report --config config/final_outputs.yml
.venv/bin/python -m pytest -q
```

Source acquisition, exact discovery and alias/model setup are documented in [Steps 1–12](../steps_1_12.md). The measured benchmark is reproducible from config/benchmark.yml with fresh paths. Rendering commands also need new output directories, and copied report configs need new report/deck filenames. The dependency environment is pinned in requirements.lock; Matplotlib is supplied by the analysis extra. No new paid queries were used for remediation.

## Evidence index

- [Active pipeline](../../outputs/handoff/active_pipeline.json).
- [Correction report](../../outputs/tables/remediation/step23-20261201-v1_1/REPORT.md).
- [Project audit](../../outputs/tables/remediation/step23-20261201-v1_1/PROJECT_AUDIT.md).
- [Source change summary](../../outputs/tables/remediation/step23-20261201-v1_1/summary.json).
- [Publisher metadata audit](../../outputs/tables/remediation/step23-20261201-v1_1/publisher_dates.csv).
- [Additional review labels](../../outputs/tables/remediation/step23-20261201-v1_1/fresh_review.csv).
- [Independent numerical replay](../../outputs/tables/analytics/remediated-final-20261201/independent_verification.json).
- [Case studies](../../outputs/case_studies/step24-remediated-20261201/README.md).
- [Benchmark](../../outputs/tables/benchmark/step25-20261201/README.md).
- [Figure gallery](../../outputs/charts/final/step26-remediated-20261201/README.md).
