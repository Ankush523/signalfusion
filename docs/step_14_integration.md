# Step 14 — three-source PySpark join

Completed using the exact build order in PROJECT_CONTEXT.md §21. The current
Step 14 run is `strict-media-v1.4-20261201`, using the active corrected media data.
The earlier `strict-20261125` run remains historical. Steps 15–22 now follow this
refreshed join; see `docs/steps_15_22.md`.

## Reproduce

```bash
.venv/bin/python -m signalfusion.transform.build_gold --config config/integration.yml --run integration-reproduction
.venv/bin/python -m pytest -q tests/test_integration.py
```

A working Java/PySpark installation is required. Spark opens a local gateway socket.
Dates and dictionary version come from `config/project.yml`; technology IDs come
from the frozen technology map. Source locations and Spark settings are in
`config/integration.yml`. The dictionary lock is verified before processing.

## Result

- `outputs/tables/integration/strict-media-v1.4-20261201/technology_monthly_features.csv`
- `outputs/tables/integration/strict-media-v1.4-20261201/run.json`

The CSV is a reviewable checkpoint of the Spark join: 264 unique technology-month
rows, 11 technologies, November 2024–October 2026. The Spark schema uses DATE for
month and LONG for counts. The manifest preserves the typed schema, input/config
hashes, output hash, null counts, Spark version, and coverage summary. Source CSVs
remain unchanged. Monthly rows retain their original source-specific audit links
through technology_id + month; underlying article/repository/work IDs remain in
the corresponding source audit tables.

The join starts from a complete configured technology × month calendar. Each source
must provide exactly that key set, with no duplicates, unknown IDs, out-of-window
months, malformed dates, negative/fractional/overflow counts, or contradictory
primary coverage. Invalid handoffs fail with sample offending records; missing
source rows are never inferred to be zero. Explicit complete-month zeroes survive.

All source fields are preserved. `coverage_status` becomes
`research_coverage_status`, `developer_coverage_status`, or `media_coverage_status`
to avoid collisions. Research coverage is marked complete based on its validated
Step 10 acquisition. `observed_*`, archive/day gaps, and optional warnings survive.

- June 2025: developer and media primary counts remain NULL (11 rows).
- July 2025: media primary counts remain NULL (11 rows).
- December 2025: the developer optional fork count remains NULL despite complete
  primary developer coverage. `optional_metric_warnings` explains this limitation.
- 242 rows have `all_sources_complete=true`, meaning complete primary source
  coverage; this flag does not certify every optional metric or matching precision.

An independent CSV comparison verified every input cell against its joined output.
All 84 repository tests passed, including 12 new integration checks covering
unknown-versus-zero behavior, duplicate/missing/extra keys, malformed dates,
invalid counts, and contradictory coverage or observed values.
No scores or normalization bounds are computed. The small monthly checkpoint is
collected after the Spark join for CSV export; the source-scale acquisition tables
are not collected. Parquet storage is handled separately by completed Step 15.

The GDELT matching review remains assistant-based; independent team validation is
Step 23. Sparse/zero matches (especially SF014/SF016/SF019) do not establish an
absence of real-world media coverage.

Following the audit, v1.4 media normalization and raw-input snapshots are active.
The corrected exports arrived December 1; promotion and the fresh integration
run are complete. See
`outputs/handoff/rahul/media_v1_4/status.json`. No rows were synthesized from the
incomplete audit exports to stand in for missing raw inputs.
