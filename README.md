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
| `data/gold/` | Monthly source Parquet tables; unified scores remain future work |
| `outputs/tables/` | Supplied discovery results and future generated tables |
| `outputs/charts/`, `outputs/case_studies/` | Future analytical outputs |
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
rows while preserving unknown counts for incomplete coverage. Step 15 (unified
Parquet persistence) is next. No scoring/report stages were run.

An audit found a media Unicode-normalization gap and missing raw reproduction
inputs. Code fixes and a replayable input-snapshot workflow are implemented;
[the v1.4 extraction handoff](outputs/handoff/rahul/media_v1_4/README.md) is ready.
New raw exports are still required before regenerating media and joined outputs.
