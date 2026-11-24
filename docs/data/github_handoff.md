# GitHub developer-data handoff — strict v1.0.0

The authoritative files are:

- `outputs/tables/github/github_repo_map.csv`: 47 reviewed stable repository IDs.
- `outputs/tables/github/developer_monthly.csv`: 264 rows for 11 technologies.
- `outputs/tables/github/archive_coverage.csv`: 24 monthly coverage records.
- `outputs/tables/github/repository_monthly.csv`: supporting repo/month counts.
- `outputs/tables/github/technology_shortlist.csv`: the frozen strict Top 50 scope.

The successful versioned run is `outputs/tables/github/strict-20261124/`.
Its `run.json` preserves source checksums and limitations. Matching Silver and
Gold Parquet directories use the same run name. Prior 12-technology/58-repository
exports are historical versions, not current integration inputs.

The window is November 2024 through October 2026. There are 15,779 observed
PushEvents in the selected cohort. PushEvent counts are event counts, not commit
counts; active repositories are distinct mapped IDs with at least one PushEvent.
The map is assistant-reviewed, source-backed and user-authorized, not an
independently human-validated precision estimate or an exhaustive GitHub census.
Some mapped repositories were created during the window. Current metadata define
retrospective labels, not point-in-time discoverability. The MathSearch MediaWiki
repository is a Gerrit mirror; its GitHub PushEvents include mirror activity.

The public ClickHouse GH Archive mirror is a read-only acquisition endpoint.
Strict query overflow settings reject partial aggregates. Stable numeric repo
IDs retain activity through renames. Eighteen missing mirror hours are replaced
with original validated GH Archive gzip files; they are excluded from mirror
queries to prevent double counting. Original repaired records are ID-deduplicated.
The mirror omits original event IDs, so full historical original-ID deduplication
cannot be independently guaranteed for its portion.

Two source hours remain unavailable: June 12, 2025 at 17:00 and 18:00 UTC. June
2025 primary metrics are null for all 11 technologies. `observed_*` fields retain
available lower bounds. Never replace unknown source coverage with zero. The
other 23 months have full archive-hour presence evidence, which still does not
prove every upstream public event was captured. Three original December 2025
ForkEvents lack repository IDs; they are quarantined, and December optional fork
counts are null with explicit warnings. Primary PushEvent counts are unaffected.

Unique-developer counts are omitted because the mirror does not retain stable
actor IDs. No paid cloud queries, streaming infrastructure, or lifecycle scoring
were introduced.

See [Steps 1–12](../steps_1_12.md) for the corrected discovery, dictionary freeze,
reproduction commands, and the exact Step 13 boundary. The earlier, detailed
handoff is preserved under `docs/data/versions/pre_strict_top50/`; its numeric
scope is historical. Updated Rahul inputs are in `outputs/handoff/rahul/`.
