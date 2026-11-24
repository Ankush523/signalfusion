# SignalFusion

Research-led discovery of emerging technologies from academic publications,
followed by measurement of developer activity and media attention.

Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) for the methodology and
[AGENTS.md](AGENTS.md) for engineering rules and build order.

## Repository layout

| Path | Purpose |
| --- | --- |
| `config/` | Future date, threshold, technology, and path configuration |
| `src/signalfusion/discovery/` | OpenAlex discovery and candidate ranking |
| `src/signalfusion/ingest/` | Source ingestion |
| `src/signalfusion/matching/` | Alias discovery and canonical matching |
| `src/signalfusion/transform/` | Monthly source tables and Gold joins |
| `src/signalfusion/scoring/` | Normalization, TMI, Hype Gap, and lead-lag |
| `src/signalfusion/evaluation/` | Matching validation and Spark benchmarks |
| `notebooks/exploration/` | Exploratory work, including Madeleine's original notebook |
| `tests/` | Future formula and aggregation tests |
| `data/bronze/` | Supplied source exports and future raw source data |
| `data/interim/` | Supplied intermediate CSVs awaiting pipeline integration |
| `data/silver/` | Future cleaned/matched Parquet datasets |
| `data/gold/` | Future monthly analytical and scored Parquet tables |
| `outputs/tables/` | Supplied discovery results and future generated tables |
| `outputs/charts/`, `outputs/case_studies/` | Future analytical outputs |
| `docs/` | Architecture, data handoffs, report, and presentation |

## GitHub developer data

The [GitHub data handoff](docs/data/github_handoff.md) contains 58 assistant-reviewed
repository mappings and 288 technology-month rows for the user-authorized working
scope, November 2024 through October 2026.

Use `outputs/tables/github/github_repo_map.csv`, `developer_monthly.csv`, and
`archive_coverage.csv`. Two source hours are unavailable, so June 2025 primary
metrics are null and available counts are retained in `observed_*` as lower bounds.
The pipeline and its Silver/Gold Parquet outputs are documented in the handoff.

## Research monthly data

The [research handoff](docs/data/research_handoff.md) provides
`outputs/tables/research/research_monthly.csv`: publication and distinct
institution counts for the same 12 technologies and 24 months as GitHub.
The 288-row table has been generated from complete OpenAlex publication snapshots.
A broader topic comparison table and matching/data-quality audits are included.

Source ownership is Ankush: GitHub/GH Archive; Madeleine: research;
Rahul: GDELT. The media source is now the remaining input for a three-source join.
Rahul's reference files and blank template are in `outputs/handoff/rahul/`.
