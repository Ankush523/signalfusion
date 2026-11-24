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
