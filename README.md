# SignalFusion

Research-led discovery of emerging technologies from academic publications,
followed by measurement of developer activity and media attention.

Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) for the methodology and
[AGENTS.md](AGENTS.md) for engineering rules and build order.

## Repository layout

| Path | Purpose |
| --- | --- |
| `config/` | Frozen dates, thresholds, dictionaries, and source paths |
| `src/signalfusion/discovery/` | OpenAlex discovery and candidate ranking |
| `src/signalfusion/ingest/` | Source ingestion |
| `src/signalfusion/matching/` | Alias discovery and canonical matching |
| `src/signalfusion/transform/` | Monthly source tables and Gold joins |
| `src/signalfusion/scoring/` | Normalization, TMI, Hype Gap, and lead-lag |
| `src/signalfusion/evaluation/` | Matching validation and Spark benchmarks |
| `notebooks/exploration/` | Exploratory work, including Madeleine's original notebook |
| `tests/` | Discovery, matching, source-quality and aggregation tests |
| `data/bronze/` | Supplied source exports and future raw source data |
| `data/interim/` | Supplied intermediate CSVs awaiting pipeline integration |
| `data/silver/` | Cleaned and matched Parquet datasets |
| `data/gold/` | Source/monthly feature and score Parquet datasets |
| `outputs/tables/` | Discovery, source metrics, scores, rankings and lag results |
| `outputs/charts/`, `outputs/case_studies/` | Lead-lag diagnostics and five provisional case studies |
| `docs/` | Architecture, data handoffs, report, and presentation |

## GitHub developer data

The [GitHub data handoff](docs/data/github_handoff.md) contains 47 assistant-reviewed
repository mappings and 264 technology-month rows for the user-authorized working
scope, November 2024 through October 2026.

Use `outputs/tables/github/github_repo_map.csv`, `developer_monthly.csv`, and
`archive_coverage.csv`. Two source hours are unavailable, so June 2025 primary
metrics are null and available counts are retained in `observed_*` as lower bounds.
The pipeline and its Silver/Gold Parquet outputs are documented in the handoff.

## Research monthly data

The [research handoff](docs/data/research_handoff.md) provides
`outputs/tables/research/research_monthly.csv`: publication and distinct
institution counts for the same 11 technologies and 24 months as GitHub.
The 264-row table has been generated from complete OpenAlex publication snapshots.
A broader topic comparison table and matching/data-quality audits are included.

Source ownership is Ankush: GitHub/GH Archive; Madeleine: research;
Rahul: GDELT. The reviewed [media handoff](docs/data/media_handoff.md) now provides
the third monthly source, using rules v1.3 and documented review decisions.

## Frozen initial pipeline

[Steps 1–12](docs/steps_1_12.md) are implemented with a strict global Top 50
shortlist, real SentenceTransformer/Chroma alias discovery, and dictionary v1.0.0.
The current scope is 11 technologies, 47 repositories, and 264 rows per monthly
source. Earlier 12-technology outputs are versioned history. Steps 13 and 14 are
complete: [the PySpark integration](docs/step_14_integration.md) produces 264 joined
rows while preserving unknown counts for incomplete coverage.

An audit found a media Unicode-normalization gap and missing raw reproduction
inputs. Code fixes and a replayable input-snapshot workflow are implemented;
[the v1.4 extraction handoff](outputs/handoff/rahul/media_v1_4/README.md) is ready.
Rahul's raw exports were received December 1; v1.4 is active and the join refreshed.

## Analytical checkpoint — Steps 15–22 complete

[Steps 15–22](docs/steps_15_22.md) deliver verified Parquet, frozen global
normalization, R/D/M, TMI, three-month change, Hype Gap, ranking and lead-lag
results. The active run is `outputs/tables/analytics/momentum-20261201-v2/`;
[active_pipeline.json](outputs/handoff/active_pipeline.json) identifies all inputs
and outputs. All 101 tests pass; independent numerical checks reproduce the results.

The October 2026 ranking has six technologies above TMI 30, of which only Access
control systems has positive three-month change. Diagnostic plots are available.
Results are retrospective and exploratory, not causal or forecasting evidence.
The [Step 23 assistant review](outputs/tables/validation/step23-20261201/REPORT.md)
has now reviewed 198 records and five analytical examples. It found five media
false positives, 13 relevant research exclusions in the spot check, and scope/
timing questions. Those findings require remediation; the active scores remain
the pre-correction baseline. All 104 tests pass. Independent human/team review
is still outstanding; its [queues](outputs/handoff/step23_review/README.md) are
preserved.

The [five Step 24 case studies](outputs/case_studies/step24-20261201/README.md)
include charts, reviewed source examples, monthly evidence and sensitivity checks.
They are provisional while Step 23 findings remain unresolved. All 107 tests pass;
the evidence generator was replayed in a fresh directory and all five figures
were visually inspected.

## Final review deliverables — Steps 25–28

The [delivery record](docs/steps_25_28.md) links the measured Spark benchmark,
[17 final figures](outputs/charts/final/step26-20261201/README.md),
[report](docs/report/signalfusion_report.md),
[browser report](docs/report/signalfusion_report.html), and
[23-slide offline presentation](docs/presentation/signalfusion_presentation.html).
The deck is HTML with inline SVG figures, speaker notes and print controls;
it is not a PowerPoint file. Arrow keys navigate and N toggles notes.

The benchmark uses 197,569 and 545,401 actual GH Archive events, comparing CSV,
unpartitioned Parquet and month-partitioned Parquet with 36 measured queries.
The larger Parquet full scan is 1.69× as fast as CSV and uses 72.4% less storage.
Partitioning is slower than unpartitioned Parquet at this scale. Timings, task
input bytes, stages, shuffle metrics, plans and source checksums are preserved.

All 110 tests pass. Report/presentation conclusions remain provisional until
Step 23 matching/timing findings and independent team review are resolved.
The current active score baseline is unchanged. Reproduction commands and
presentation-preview limits are documented in the delivery record.
