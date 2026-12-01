# Research monthly handoff — strict v1.0.0

The authoritative source table is `outputs/tables/research/research_monthly.csv`:
264 unique technology/month rows for the same 11 technologies and 24 months as
GitHub, November 2024 through October 2026.

```text
technology_id,month,publication_count,unique_institutions
```

The complete acquisition contains 21,853 distinct candidate work IDs. The
technology table contains 5,852 publications satisfying the frozen definition:
mapped primary topic AND an approved title/abstract phrase. Publication types
are article/preprint. Counts use actual publication dates, not quarterly-total
interpolation. The broader `research_topic_monthly.csv` retains all candidate
publications; it is not interchangeable with the narrower technology definition.

The 16,001 unmatched publications are preserved with IDs and reasons under
`outputs/tables/research/strict-20261124/` and in Silver Parquet. Quality metrics,
topic mapping, comparison to original quarterly exports, and validation samples
are provided alongside the main table. This is conservative phrase matching;
missing abstracts or terminology can reduce recall. No perfect matching or
independent human precision is claimed.

Institution counts are distinct known institution IDs across matched works,
never sums of per-paper institution counts. Full authorships were retrieved for
seven truncated works before affiliations were counted. Missing source
institutions remain visible in quality counts; none are invented.

Four retained technologies reuse their complete validated monthly snapshots.
Seven new Top 50 technologies were acquired efficiently over complete topic
periods. Derived monthly partitions explicitly filter the original period pages
by publication month; their counts are not falsely labeled monthly API totals.
Every original period passes unique-ID/API-count reconciliation. The source
acquisition manifest and per-page hashes are retained under
`data/bronze/openalex/research/strict-20261124/`.

Dictionary v1.0.0 freezes the source-topic map and reviewed aliases. The current
scope is strictly derived from the corrected global Top 50. The earlier
12-technology data remain versioned history. Current metadata, affiliations and
topic labels are retrospective; no present-day citation values or citation-based
sorting enter research counts. This is not a prospective forecasting validation.

The successful versioned run is `outputs/tables/research/strict-20261124/`.
Silver matched/unmatched records are under
`data/silver/openalex_tech_mentions/strict-20261124/`; Gold monthly Parquet is
under `data/gold/research_monthly/strict-20261124/`.

The frozen aliases are in `config/dictionary_versions/v1.0.0/` and checked by
`config/dictionary_lock.json`. See [Steps 1–12](../steps_1_12.md) for review evidence
and reproduction. `outputs/handoff/source_readiness.json` verifies matching
research/developer calendars and preserves the known June 2025 developer gap.
The research source is now integrated with active v1.4 media and developer data.
Current outputs through Step 22 are listed in `outputs/handoff/active_pipeline.json`.
The original Rahul reference/dictionary/template remain in `outputs/handoff/rahul/`.
