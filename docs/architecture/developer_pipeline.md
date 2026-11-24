# GitHub and GH Archive developer pipeline

**Current delivery:** the user authorized proceeding with the working scope.
The repository map and historical monthly CSVs are now exported. Read the
[data handoff](../data/github_handoff.md) for authoritative paths, the 58-repo
cohort, source-gap treatment, and mirror acquisition/reproduction. The sections
below describe the original direct-archive workflow and review controls.

This work follows Ankush's explicit request to proceed with Rahul's GitHub tasks
while the OpenAlex methodology reconciliation is deferred. Supplied discovery
outputs remain unchanged. No final technology selection has been assumed.

## Current deliverables

- `outputs/tables/github/proposed_technology_shortlist.csv`: 12 proposed
  technologies with original OpenAlex topic IDs, review-pool ranks, growth
  values, and scope concerns. Seven come from the supplied Top 50; five come
  from the supplied 150-row review pool. The authorized working version is now
  `outputs/tables/github/technology_shortlist.csv`.
- `config/technology_dictionary.csv`: reviewed GitHub-only working aliases.
  This is not an exhaustive alias list or a cross-source dictionary.
- `config/github_repository_reviews.csv`: review decisions keyed by stable
  GitHub repository ID and technology ID, with assistant-review evidence.
- Configurable REST repository discovery, hourly archive acquisition, PySpark
  event filtering, Parquet output, and monthly CSV export.
- Tests covering matching, approvals, coverage, duplicates, UTC boundaries,
  zero filling, and a complete synthetic month through the production pipeline.

The direct-archive command requires complete original input. The delivered
historical export uses the separate mirror backend and original-gap repair,
with incomplete source months marked unknown rather than fabricated.
Test fixtures are synthetic and stay in pytest temporary directories.

## Setup

Use Python 3.12 and Java 17. From the repository root:

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m signalfusion.cli spark-smoke
```

The virtual environment is ignored by Git. A GitHub token is optional for public
metadata queries and must be supplied as `GITHUB_TOKEN` in the shell. `.env`
files are not loaded automatically or committed. No API secrets are stored in
snapshots or run manifests.

`config/developer.yml` freezes the intended measurement window to November 2024
through October 2026, matching Madeleine's notebook. Its paths resolve relative
to the repository, not the caller's working directory. Technology IDs beginning
with `SF` distinguish our proposed canonical technologies from OpenAlex topic IDs.

## 1. Review technology scope and aliases

Review the proposed shortlist, including the scope concerns. In particular,
constraint programming is narrower than its source topic, the topic-modeling
description covers broader NLP, and the speech topic combines recognition and
synthesis. These require a consistent research/developer/media definition before
final selection. Older methods are candidate comparison cases, not automatically
claims of newly invented technologies.

Edit the dictionary to retain the chosen technologies and approved aliases.
Set `approved` to `yes` only for accepted aliases. `source_scope` is `github` or
`all`. Optional semicolon-separated `context_terms` require at least one matching
context phrase. Ambiguous acronyms are intentionally omitted from the proposal.

## 2. Discover and review repositories

```sh
# Proposed aliases can generate candidates without approving them.
.venv/bin/python -m signalfusion.cli discover-repos --run proposed-review --proposed

# After alias approval, use the normal production discovery command.
.venv/bin/python -m signalfusion.cli discover-repos --run approved-alias-search
```

Each run writes:

- Bronze GitHub API snapshots including query, page, observation timestamp,
  full API response, and stable repository ID.
- `repository_candidates.csv` with matched alias, field, source snapshot,
  repository creation timestamp, URL, description, topics, and pending review.
- `unmatched_repositories.csv` for search hits that fail local token matching.
- `search_coverage.json` with reported totals, retrieved counts, truncation, and
  API incomplete-result flags.

Normalization uses NFKC Unicode normalization, case folding, punctuation-to-space,
whitespace collapse, and complete token-phrase boundaries. Topic tags are
matched individually. Matches are against repository name, description, and
topics; README text and individual historical events are not classified.

Search is a bounded candidate retrieval process, not an exhaustive GitHub census.
If a search is interrupted, rerun the same command with `--resume` to reuse saved
pages. Keep its dictionary and search settings unchanged while resuming.
The default is two pages of 100 repositories per alias, ordered by latest update.
It can favor recently updated repositories. GitHub imposes a 1,000-result search
cap, and its own search-index limits can also affect recall. Review coverage and
expand queries before fixing the final repository universe. No stars threshold
is used. Forks are excluded by default; archived repositories are retained.

Record repository decisions in `config/github_repository_reviews.csv` using
`decision` = `approved`, `rejected`, or `pending`, plus `reviewed_by`,
`reviewed_at` (ISO datetime), and notes. Review both software relevance and
whether a repository is an implementation, tutorial, reading list, or unrelated
name match. A repository may map to multiple technologies only through separate
explicit review decisions. Complete the review sheet, then run:

```sh
.venv/bin/python -m signalfusion.cli build-repo-map \
  --candidates outputs/tables/github/approved-alias-search/repository_candidates.csv
```

This writes a versioned `github_repo_map.csv` and a review audit. Missing,
pending, and rejected reviews are not admitted. Approved repository mappings
also require an approved matching alias and unambiguous context. Later monthly
processing writes the full reviewed map as Silver Parquet.

For an initial precision review, prepare a reproducible sample of unique
repo/technology pairs (five per technology by default):

```sh
.venv/bin/python -m signalfusion.cli review-sample \
  --candidates outputs/tables/github/proposed-shortlist-live/repository_candidates.csv \
  --output outputs/tables/github/repository_review_sample.csv
```

This sample is selected by deterministic SHA-256 ordering, not relevance or
popularity. Every row remains pending. It helps review matching quality; it does
not select the final repository universe or justify approving unreviewed rows.
Copy completed review decisions to the configured repository review CSV before
building the map. Keep the original candidates and observation timestamps.

## 3. Acquire GH Archive events

GH Archive publishes hourly compressed newline-delimited JSON. A one-hour
acquisition/ingestion check is separate from monthly measurement:

```sh
.venv/bin/python -m signalfusion.cli download-archive \
  --start 2024-11-01T00:00:00 --end 2024-11-01T01:00:00
.venv/bin/python -m signalfusion.cli spark-smoke \
  --archive data/bronze/gharchive/2024-11-01-0.json.gz
```

Download complete UTC intervals in manageable batches. The end is exclusive.
Files stream to `.part` paths, are gzip-CRC-validated, and become final only
after successful completion. Existing files are validated and reused. Per-batch
coverage manifests retain each hour, URL, path, byte size, checksum, and status.
Failed downloads remain explicit; rerun the same interval after addressing the
failure. Download alone does not make incomplete months eligible for scoring.

The full configured interval spans 17,520 hourly archives. These are global
public events before repo filtering, so downloading all of them can take
substantial disk space and time. Only one hour is used for the initial live
ingestion check. GH Archive also offers public BigQuery tables for a larger
backfill; that is an alternative requiring a configured Google project, not an
already executed or implemented backend here. No paid cloud queries are issued.

Archive acquisition completeness means every requested GH Archive hour is
present. It does not guarantee GitHub captured every public event. Event delivery
can lag creation; archive collection boundaries and event `created_at` boundaries
may differ. The current implementation filters `created_at` to the configured
window from archives acquired for that same interval; boundary delays are a
limitation to assess for the final report.

## 4. Aggregate and export

Once all requested hours and approved mappings are present:

```sh
.venv/bin/python -m signalfusion.cli developer-monthly \
  --repo-map outputs/tables/github/reviewed/REVIEW_VERSION/github_repo_map.csv \
  --coverage data/bronze/gharchive/coverage-START-END.json \
  --run developer-full-window
```

Pass multiple coverage manifests after `--coverage` when acquisition was batched.
The command verifies every expected hour and checksum before aggregation. Missing
or failed hours stop the run; they never become fabricated zero activity. Every
approved technology must have at least one reviewed repository mapping.

Spark uses UTC timestamps and explicit schemas. Malformed events are saved to an
audit and block publication. Conflicting duplicate event IDs also block the run.
Identical duplicate IDs count once, and duplicate mapping pairs count once.
Matching uses numeric repository IDs, so a rename does not split activity.

Outputs:

| Path | Contents |
| --- | --- |
| `data/silver/github_repo_map/RUN/` | Reviewed mapping and evidence in Parquet |
| `data/silver/github_events/RUN/` | Technology-matched events with source file, partitioned by month |
| `data/gold/developer_monthly/RUN/` | Monthly metrics in Parquet, partitioned by month |
| `outputs/tables/github/RUN/developer_monthly.csv` | Single, sorted CSV for integration |
| `outputs/tables/github/RUN/unmatched_event_counts/` | Audit counts by source archive and event type |
| `outputs/tables/github/RUN/run.json` | Coverage, input checksums, event counts, and limitations |

The monthly CSV has exactly one row per approved technology per configured month:

```text
technology_id,month,push_events,active_repositories,unique_developers,
pull_request_events,fork_events,issue_events,watch_events
```

`month` is the first day of the month. `push_events` counts distinct PushEvent
IDs, not commits. `active_repositories` and `unique_developers` count distinct
repositories/actor IDs participating in PushEvents. Missing actor IDs do not
contribute to unique-developer counts. The optional event metrics count their
respective event IDs. A reviewed repo mapped to two technologies contributes to
both; do not sum technologies as a unique global developer total.

With complete input coverage, absent matching activity becomes zero on the full
technology × month calendar. Monthly counts are collected to the driver only
after Spark aggregation; raw events are not loaded into Python memory.

Each run needs a new name. Parquet writes do not overwrite existing runs. Failed
runs may contain partial outputs without `run.json`; only a completed run manifest
marks a successful export. Use that manifest together with the CSV and Parquet.

## Historical interpretation

Current GitHub descriptions/topics and current search results define a
retrospective repository cohort. They are not historical evidence that the same
aliases existed or repositories were discoverable at each past date. Metadata
observation times are preserved, and run manifests record `historical_labels:
false`. Deleted/private repositories and public-event capture limits also affect
coverage. No prospective emergence or causal claim should rely on these labels
without historical validation. Star counts and present-day popularity do not
enter developer scores.

## Primary references

- [GH Archive file format, hourly downloads, and BigQuery option](https://www.gharchive.org/)
- [GitHub search API, limits, pagination, and incomplete results](https://docs.github.com/en/rest/search/search)
