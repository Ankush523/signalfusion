# Monthly research handoff

Current ownership is Ankush: GitHub/GH Archive and integration; Madeleine:
OpenAlex research; Rahul: GDELT media. `PROJECT_CONTEXT.md` records this update.
The research question, frozen formulas, and other project requirements remain
unchanged.

## Delivered files

- `outputs/tables/research/research_monthly.csv`: the technology-level source
  table for joining with developer and media data.
- `outputs/tables/research/research_topic_monthly.csv`: broader primary-topic
  counts retained for comparison with discovery.
- `outputs/tables/research/research_quality.csv`: candidate/matched counts,
  unavailable abstracts, and missing affiliations by technology-month.
- `outputs/tables/research/technology_topic_map.csv`: canonical technology IDs
  and the original OpenAlex topic IDs.
- `outputs/tables/research/discovery_reconciliation.csv`: refreshed quarterly
  topic totals compared with Madeleine's preserved exports.
- `outputs/tables/research/research_match_review_sample.csv`: five matches per
  technology for team validation. This is a convenience sample, not a statistical
  precision estimate or a completed human review.

The successful run and full unmatched-work audit are under
`outputs/tables/research/research-20261124/`. Its `run.json` and the acquisition
manifest preserve checksums and source provenance. Root-level delivered CSVs
are verified copies; `handoff_status.json` records their checksums.

## Coverage and measurement

The monthly table has **288 unique rows**: the same 12 technology IDs and 24
complete calendar months as GitHub, November 2024 through October 2026.

```text
technology_id,month,publication_count,unique_institutions
```

Counts come from actual publication dates retrieved from OpenAlex, not by
splitting quarterly totals or interpolation. The acquisition contains **114,157
distinct candidate work IDs**, across all 288 topic-month partitions and 732
API pages. Every partition's unique ID count equals its API `meta.count`.
Publication types are `article|preprint`, matching Madeleine's extraction.

To avoid treating a broad research topic as the narrower canonical technology,
`research_monthly.csv` requires both:

1. The configured primary OpenAlex topic.
2. An approved descriptive phrase in the title or reconstructed abstract.

The 71 research aliases are in `config/research_aliases.csv`; source-topic
mapping and scope concerns are in `config/openalex_technology_map.csv`.
These are assistant-reviewed working definitions under the user-authorized
scope, not a claim of completed joint human validation. GitHub-specific project
names such as AutoGen are not automatically reused as research/media aliases.

**36,133 works** meet the technology text rule. The remaining **78,024** are
preserved with IDs and exclusion reasons in the unmatched CSV and Silver
Parquet. This conservative rule can miss relevant works whose abstract is
unavailable or whose terminology is not in the dictionary. It does not establish
perfect matching precision or recall. The broader topic table contains all
114,157 candidates; do not substitute it without considering its broader scope.

`publication_count` counts distinct OpenAlex work IDs. A preprint and article
that OpenAlex represents separately can both count; no unvalidated title-based
merging is performed. Institution counts are distinct institution IDs across
all known affiliations on matched works, not sums of per-paper institution
counts. Institutions repeated across authors or papers count once per
technology-month. Empty source affiliations do not invent institutions.

For **75 works** with truncated list-endpoint authorships, full single-work
records were retrieved before institutions were counted. Their separate source
files and checksums are recorded in the run manifest.

## Data version and historical interpretation

Madeleine's corresponding full-topic quarterly exports sum to 114,817 works;
the current API returns 114,157, a difference of -660. The reconciliation CSV
records each technology-quarter difference. Her files and rankings were not
edited. OpenAlex is a changing metadata index, so refreshed counts are not
forced to match an older export.

The raw snapshots were observed in November 2026. Topic assignments, available
abstracts, and affiliations are current metadata applied to historical
publication dates. These are retrospective monthly activity counts, not proof
of what was discoverable at every past date. No present-day citation counts,
citation-based sorting, or future publication dates enter the metric.

The configured 200-result page size is currently accepted by OpenAlex as legacy
behavior; its documented supported maximum is 100. Acquisition validates the
actual returned size and falls back to 100 if 200 is rejected. Snapshot manifests
record the actual size. Data were acquired within the provider's keyless daily
allowance, without buying API credits or registering an account. For later
larger refreshes, set `OPENALEX_API_KEY` locally. Keys are only sent in headers
and never saved in snapshots.

## Reproduction

```sh
# Reuses cached pages when the run and filter parameters are identical.
.venv/bin/python -m signalfusion.cli fetch-research --run research-20261124

# Use a new output name; immutable outputs are not overwritten.
.venv/bin/python -m signalfusion.cli research-monthly \
  --acquisition data/bronze/openalex/research/research-20261124 \
  --run research-reproduction

.venv/bin/python -m pytest -q
```

Configuration is in `config/research.yml`. A fresh data-version acquisition
requires a new run name. Failed or missing partitions stop output generation;
they never become fabricated zero activity. Empty but successfully acquired
partitions may produce genuine zeroes.

Source ingestion and matching are reusable Python modules under `src/`.
Publication and institution aggregation, technology calendars, and Parquet
writes use PySpark. Silver contains matched and unmatched publication records
under `data/silver/openalex_tech_mentions/research-20261124/`. Gold is under
`data/gold/research_monthly/research-20261124/`.

## Readiness for GDELT

`outputs/handoff/source_readiness.json` checks research/developer schema,
nonnegative counts, unique keys, and identical calendars. The remaining source
is Rahul's media table. The GitHub June 2025 gap remains explicitly incomplete;
it must not become zero during a later Gold join or scoring step.

Rahul's local handoff folder is `outputs/handoff/rahul/`. It contains the shared
technology reference, a clearly labeled blank media template, and instructions.
Nothing has been sent to Rahul and no GDELT measurements have been fabricated.

## Primary documentation

- [OpenAlex work fields and affiliation data](https://help.openalex.org/data/works/attributes/)
- [Pagination and the supported page size](https://help.openalex.org/api/paging/)
- [Truncated authorships and full work records](https://help.openalex.org/data/authorships/)
- [API rate limits and authentication](https://help.openalex.org/api/authentication/)
