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

## Madeleine's OpenAlex handoff

All 15 supplied files are preserved with their original names and contents.
See the [handoff inventory and methodology notes](docs/data/madeleine_handoff.md)
for locations, dates, and differences from the frozen specification.
The [manifest](docs/data/madeleine_handoff_manifest.json) records source paths,
schemas, row counts, and SHA-256 checksums.

The repository contains the imported OpenAlex handoff and a configurable
[GitHub/GH Archive developer pipeline](docs/architecture/developer_pipeline.md),
implemented at Ankush's request while OpenAlex reconciliation is deferred.
The developer pipeline includes a configuration loader, Python environment,
Spark smoke test, repository discovery/review, hourly archive acquisition,
monthly Parquet tables, and CSV export. Technology/alias proposals remain pending
review, so there is no final historical developer CSV yet.

The OpenAlex notebook remains reference/exploratory work and was not executed
during import. Production OpenAlex discovery and GDELT are not implemented.
