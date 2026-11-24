# GDELT input contract

Rahul owns GDELT/media. Ankush's GitHub and Madeleine's research source tables
now use the IDs in `technology_reference.csv` and the months in
`media_monthly_template.csv`.

The template contains 264 rows: 11 technologies × November 2024 through October
2026. Metric cells are intentionally blank. This is a template, not measured
data and not a file to score.

Return `media_monthly.csv` with exactly one row per technology and month:

```text
technology_id,month,unique_articles,distinct_sources
```

- Keep the exact IDs and canonical meanings in the updated reference file.
  IDs are not contiguous: eight former IDs were retired by the strict Top 50
  rebuild and must not be reused. The old template is versioned for history only.
- Use the first day of the month in `YYYY-MM-DD` format.
- Count distinct normalized article URLs, not raw GDELT rows.
- `distinct_sources` counts distinct news sources for matched articles.
- Keep dates, aliases, and inclusion/exclusion rules configurable.
- Preserve source URLs/IDs, matched aliases, dates, and provenance in supporting
  records. Log ambiguous matches and missing acquisition coverage.
- Zero means a fully acquired month with no matching articles. Missing source
  coverage must be flagged separately and must not be supplied as zero.
- Validate media-specific terminology. GitHub-only project names and acronyms
  are not automatically safe media aliases.

The frozen media dictionary is `gdelt_aliases_v1.csv`, taken from dictionary
v1.0.0. Use only `approved=yes` rows and enforce `context_terms` when present.
Standalone ambiguous acronyms marked `approved=no` must not be used. Keep the
dictionary version with your outputs. Article-level matching quality still
requires later independent validation.

The existing GitHub June 2025 source gap does not require leaving June out of
GDELT. Return all 24 months and report GDELT's own coverage independently.
