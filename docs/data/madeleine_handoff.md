# Madeleine's OpenAlex handoff

Imported from the 15 files supplied by Ankush. Originals in Downloads were left
untouched. Repository copies preserve filenames and bytes, including notebook
outputs. Checksums and exact schemas are in
[madeleine_handoff_manifest.json](madeleine_handoff_manifest.json).

## File locations

| Repository location | Files | Contents |
| --- | --- | --- |
| `data/bronze/openalex/madeleine/` | `Q1_topics.csv` through `Q8_topics.csv` | Quarterly primary-topic publication count exports |
| `data/bronze/openalex/madeleine/` | `topic_metadata.csv` | 4,516 topic metadata records |
| `data/interim/openalex/madeleine/` | `technology_topic_metadata.csv` | 2,381 metadata records after research-field selection |
| `data/interim/openalex/madeleine/` | `all_quarterly_tech_counts.csv` | 18,771 field-filtered topic-quarter records with metadata |
| `outputs/tables/openalex/madeleine/` | `technology_topic_growth.csv` | 2,353 topic-level growth records |
| `outputs/tables/openalex/madeleine/` | `top50_field_candidates.csv` | 50 supplied ranked candidates |
| `outputs/tables/openalex/madeleine/` | `technology_review_pool (1).csv` | 150 review candidates; review flags and notes are blank |
| `notebooks/exploration/` | `FinalProjectMP.ipynb` | Original exploratory extraction, filtering, and ranking notebook |

Quarterly exports contain 4,399 / 4,391 / 4,392 / 4,388 / 4,401 / 4,395 /
4,393 / 4,394 rows for Q1 through Q8 respectively. These are aggregate API
exports, not individual publication records or raw API response archives.

`data/interim/` holds imported derived CSVs so that the future Silver and Gold
directories can follow the project's Parquet convention. Supplied outputs are
kept under a contributor subdirectory to distinguish them from future
production-generated results.

## Historical window in the notebook

The notebook defines the following date ranges. The CSVs contain quarter labels
but no explicit start/end dates, so these dates describe the notebook's intended
window rather than independently verified export provenance.

| Quarter | Start | End |
| --- | --- | --- |
| Q1 | 2024-11-01 | 2025-01-31 |
| Q2 | 2025-02-01 | 2025-04-30 |
| Q3 | 2025-05-01 | 2025-07-31 |
| Q4 | 2025-08-01 | 2025-10-31 |
| Q5 | 2025-11-01 | 2026-01-31 |
| Q6 | 2026-02-01 | 2026-04-30 |
| Q7 | 2026-05-01 | 2026-07-31 |
| Q8 | 2026-08-01 | 2026-10-31 |

This is a 24-complete-month window ending before November 2026. Quarter labels
are project-relative three-month periods, not calendar quarters. The notebook
requests publication types `article|preprint`, grouped by `primary_topic.id`.
No live API requests were made during this import.

## Differences to reconcile before production integration

The supplied work is preserved as received, without treating its implementation
choices as changes to the source-of-truth project specification.

| Item | Project specification | Supplied notebook |
| --- | --- | --- |
| Initial universe | All OpenAlex primary topics | Restricts metadata to 12 research fields before ranking |
| Year 1 minimum | 50 publications | 30 publications |
| Annual growth | Year 2 greater than Year 1 | At least 30% growth |
| Year 2 minimum | 100 publications | 100 publications |
| Sustained growth | At least 3 of 4 corresponding-quarter count increases | Counts positive percentage changes; zero prior-quarter denominators become NaN and do not count as increases |
| Ranking | Descending annual growth | Descending annual growth, then absolute growth |

All rows in the supplied Top 50 and review pool happen to meet the project's
Year 1 minimum of 50. This does not establish equivalence of the candidate
universe or rankings under the full project rules.

The review pool has no completed `is_technology` or `review_notes` entries.
It is not a final technology shortlist or an approved alias dictionary.

## Notebook execution status

The notebook was read as JSON and copied without execution. It installs packages,
prompts for an API key, calls OpenAlex, and reads/writes relative to
`openalex_data/` in the current working directory. That original relative path
does not point to the imported repository layout. Configure paths in the future
production implementation before using it to regenerate data. No notebook
paths, outputs, formulas, or results were edited during organization.
