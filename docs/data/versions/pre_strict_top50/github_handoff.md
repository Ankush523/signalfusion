# GitHub developer-data handoff

The requested CSVs are now at:

- `outputs/tables/github/github_repo_map.csv`
- `outputs/tables/github/developer_monthly.csv`
- `outputs/tables/github/archive_coverage.csv`
- `outputs/tables/github/repository_monthly.csv`
- `outputs/tables/github/technology_shortlist.csv`

The successful versioned run is `outputs/tables/github/historical-20261124-v2/`.
Its `run.json` records input checksums, coverage, event counts, and limitations.
Root-level CSVs are verified copies of that run. `handoff_status.json` records
the delivered file checksums. Earlier candidate/proposal files are preserved as
history. Earlier failed runs have no success manifest.

## Scope and review

Ankush instructed Codex to proceed with the proposed scope on November 24, 2026.
The working scope contains 12 technologies linked to Madeleine's research-topic
candidates. It is a GitHub working cohort, not a replacement for the team's final
joint shortlist and alias validation across all three sources.

The map contains 58 unique repository IDs, with four or five repositories per
technology. These are assistant-reviewed implementations, libraries, and
benchmarks. Repository names, descriptions, topics, observation timestamps,
matched aliases, source snapshots, and review rationales are retained. No
human-reviewed precision statistic is claimed.

Curated seed repositories are in `config/github_repository_seeds.csv`.
`GollyGang/ready` was excluded because its metadata describes reaction-diffusion
and PDE systems rather than a supported cellular-automata alias.
`allenai/allennlp` was excluded because its metadata did not support the chosen
multimodal scope. Reading lists, portfolios, generic course repositories, and
remaining broad search hits were not automatically admitted. The original
2,033-match search pool remains available for later cohort expansion.

This is a purposive fixed software cohort, not an exhaustive census of GitHub
activity for any technology. Historical counts are retrospective because
repository descriptions/topics were observed in November 2026. Some repositories
were created during the measurement window; creation dates remain in candidate
metadata. Do not claim the same cohort was discoverable historically.

## Monthly data

The file contains **288 unique technology-month rows**: 12 technologies × 24
months, November 2024 through October 2026. There are **60,388 observed
PushEvents** across the selected cohort. Active repositories are distinct mapped
repos with at least one PushEvent in that month. Push events are not commit counts.

The main metrics are `push_events` and `active_repositories`. Optional metrics
are `pull_request_events`, `fork_events`, `issue_events`, and `watch_events`.
Unique developers are omitted because the mirror exposes actor logins without
stable actor IDs; summing per-repository distinct users would also be incorrect.

`coverage_status`, `missing_archive_hours`, `observed_*`, and
`optional_metric_warnings` carry source-quality information.

### June 2025 is incomplete

Two original source files were unavailable (HTTP 404):

- `2025-06-12-17.json.gz`
- `2025-06-12-18.json.gz`

For all 12 June 2025 rows, main metrics are **null** (blank in CSV). Available
event counts remain in `observed_*` as lower bounds. Do not substitute zeroes,
treat these values as complete observations, or use them directly for scoring.
The other 23 months have witnessed coverage for every expected archive hour,
subject to upstream/mirror limitations below.

Of 17,520 expected hours, 17,518 have coverage evidence. Missing source data is
kept distinct from genuine zero activity.

### December 2025 fork counts need caution

Three original December 6 ForkEvents have valid event IDs and timestamps but no
repository ID/name. They are preserved in the run's `invalid_events/` Parquet
audit and summarized in `unattributable_event_counts.csv`.

They cannot affect PushEvent or active-repository metrics. December 2025
`fork_events` is null for every technology because those three forks cannot be
assigned reliably. `observed_fork_events` retains the attributable lower bound,
and `optional_metric_warnings` explains the issue. No malformed primary events
were accepted.

## Acquisition and provenance

The backfill uses the public ClickHouse GH Archive mirror as an HTTP acquisition
service, followed by local PySpark transformation and Parquet storage. No
ClickHouse server, paid cloud project, streaming service, or scheduler was added.

Stable repository IDs filter mirror data before transfer. All queries set
`read_overflow_mode`, `result_overflow_mode`, and `timeout_overflow_mode` to
`throw`; partial aggregates are rejected. Query SQL, response statistics, result
rows, and observation timestamps are saved under
`data/bronze/gharchive/mirror/`.

Coverage uses public, release, wiki, membership, and fork events per source
archive hour. These witnesses establish hour presence, not proof that every
upstream event or event type was captured. The name-sorted table used for
witnesses is a materialized view of the repo-ID-sorted source table; its
definition is saved in `loader_mv.json`.

Eighteen mirror-gap hours were repaired using original GH Archive gzip files.
They contain 1,989,405 raw events; 368 valid in-window events match the cohort.
Original files were gzip-validated and checksummed. Those hours are excluded
from the mirror query before original contributions are added, preventing
double counting. Original event IDs are retained and deduplicated for those files.

The mirror does not retain original event IDs. Its metrics count ingested event
rows, so historical ID deduplication cannot be independently guaranteed for the
mirror portion. Do not claim full original-ID deduplication for this export.
A separate comparison matched all nine relevant cohort events in the original
November 1, 2024 sample hour to the mirror, across five repo/event pairs. This is
a limited acquisition check, not validation of every historical row. See
`outputs/tables/github/mirror_validation.json`.

## Reproduction

From the repository root, with Python 3.12, Java 17, and the installed environment:

```sh
.venv/bin/python -m signalfusion.cli seed-repos --run curated-cohort

.venv/bin/python -m signalfusion.cli build-repo-map \
  --candidates outputs/tables/github/curated-cohort/repository_candidates.csv

# Recompute from exact saved snapshots and original gap files; use a new run name.
.venv/bin/python -m signalfusion.cli developer-mirror \
  --repo-map outputs/tables/github/github_repo_map.csv \
  --mirror-directory data/bronze/gharchive/mirror \
  --run historical-reproduction

# For fresh acquisition, use a new directory to preserve prior evidence.
.venv/bin/python -m signalfusion.cli fetch-mirror \
  --repo-map outputs/tables/github/github_repo_map.csv \
  --directory data/bronze/gharchive/mirror-refresh

.venv/bin/python -m pytest -q
```

The map is Silver Parquet under
`data/silver/github_repo_map/historical-20261124-v2/`.
Repository-month counts and original gap events are Silver Parquet under
`data/silver/github_events/historical-20261124-v2/`.
Monthly technology metrics are Gold Parquet under
`data/gold/developer_monthly/historical-20261124-v2/`.

## Primary source documentation

- [GH Archive source files and format](https://www.gharchive.org/)
- [Public mirror access and limits](https://github.com/ClickHouse/sql.clickhouse.com)
- [Mirror schema and dataset](https://clickhouse.com/demos/explore-github-with-clickhouse-powered-real-time-analytics)
