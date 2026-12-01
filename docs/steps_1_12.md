> Historical checkpoint: current corrected sources/results use dictionary v1.1.1. See the [current audit](../outputs/tables/remediation/step23-20261201-v1_1/PROJECT_AUDIT.md) and [active pointer](../outputs/handoff/active_pipeline.json). Earlier counts and review statuses below describe that prior checkpoint.

# Steps 1–12 completion record

The user explicitly chose a strict rebuild from the corrected global Top 50.
No expanded review-pool exception is used. This document records the historical
Steps 1–12 checkpoint; the current Steps 1–22 status is in PROJECT_CONTEXT.md §26
and `outputs/handoff/active_pipeline.json`.

| Step | Delivered evidence | Status |
| --- | --- | --- |
| 1. Repo/environment | `pyproject.toml`, `requirements.lock`, configuration loaders, Spark smoke test | Complete |
| 2. Freeze dates | `config/project.yml`; November 2024–October 2026 | Complete |
| 3. OpenAlex topic counts | Eight preserved primary-topic exports; validated IDs/counts and source checksums | Complete from contributor snapshots |
| 4. Eight-quarter table | `outputs/tables/discovery/exact-20261124/topic_quarterly.csv` and Silver Parquet | Complete |
| 5. Growth/volume filters | Production PySpark transform; Year 1 ≥50, Year 2 ≥100, positive annual growth, ≥3 positive count comparisons | Complete |
| 6. Global Top 50 | `outputs/tables/discovery/exact-20261124/top50_topics.csv`; independently recomputed from raw exports | Complete |
| 7. Technology shortlist | All 50 topics dispositioned; 11 identifiable technologies selected strictly within Top 50 | Complete, assistant qualitative review |
| 8. Chroma alias discovery | 451 representative source documents; 1,272 indexed records; 631 proposals; real pinned SentenceTransformer + persistent Chroma | Complete |
| 9. Freeze dictionary | `config/dictionary_versions/v1.0.0/`, source scopes, context rules, decisions, checksums, mutation guard | Complete, assistant qualitative review |
| 10. Research monthly | 264 rows, 5,852 matched publications; publication/institution counts, CSV and Parquet | Complete |
| 11. Repository identification | 47 distinct reviewed stable-ID mappings across all 11 technologies | Complete, assistant qualitative review |
| 12. Developer monthly | 264 rows, 15,779 observed PushEvents; CSV, Parquet, coverage and exclusion audits | Complete with explicit source limitation |

## Exact discovery

The topic universe includes all 4,516 metadata topics, including zero-publication
topic-quarter groups; 4,412 IDs appear in the supplied count exports. No research
field prefilter is applied. 3,406 topics pass the frozen filters. Ranking uses
annual growth descending, with topic ID ascending only to make ties deterministic.
Zero-to-positive corresponding-quarter count growth is positive; it is not lost
through an undefined percentage denominator.

Discovery runs from Madeleine's frozen, complete-quarter exports. This work
validates and processes those supplied counts; it does not claim a new global
API count refresh. The metadata and every source export are checksummed in
`outputs/tables/discovery/exact-20261124/source_manifest.json`.

The 50-topic inclusion/exclusion review is
`outputs/tables/discovery/exact-20261124/top50_review.csv`. The selected scope is
`outputs/tables/discovery/technology_shortlist.csv`. Every selected topic has
global rank ≤50. Four IDs are retained from the former cohort. Eight former IDs
are retired, never repurposed; old data remain in versioned folders.

## Alias review and dictionary freeze

The model is `sentence-transformers/all-MiniLM-L6-v2`, pinned to revision
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Sampling and CPU execution are
deterministic. Only representative text and terminology are embedded, not every
external record. Chroma query distances propose terminology; they never determine
R/D/M, publication counts, event matches, or momentum scores.

All 631 proposals have an approved/rejected disposition in
`outputs/tables/aliases/strict-20261124-v2/alias_reviews.csv`. Broader or unrelated
neighbors such as generic information retrieval, periodic crystals, and zero
trust are not silently promoted into synonyms. Existing aliases and accepted
new terms are reviewed separately from vector distance.

The frozen dictionary contains 226 source-scoped rows: 220 approvals and six
explicit ambiguous-acronym rejections. GitHub project-name spellings remain
GitHub-only. Media aliases carry context requirements where necessary. Full
source-record matching evaluation is still Step 23; no independent human/team
review or human precision statistic is claimed.

`config/dictionary_lock.json` checks both current configuration files and their
immutable v1.0.0 copies. Monthly build commands reject dictionary mutations.
Changing a future definition requires a new version and corresponding rebuilds.

## Source limitations remain explicit

Two original GH Archive hours on June 12, 2025 remain unavailable. June 2025
primary developer metrics are null for all 11 technologies; observed lower
bounds are retained separately. The 23 other months have full archive-hour
presence evidence. Three unattributable December 2025 ForkEvents are quarantined;
December optional fork counts are null, while primary PushEvent metrics remain
usable. Unknown data are never imputed as zero.

The public GH Archive mirror lacks original event IDs. Its row counts cannot
be independently deduplicated by original ID over the full history. Original
gap-hour records do retain IDs and are deduplicated; replaced hours are excluded
from mirror queries. These limitations cannot be repaired by inventing values.

The cohort, source metadata, and aliases are retrospective. No prospective
discovery, exhaustive GitHub coverage, causal result, or final scientific
validation is claimed at this stage.

## Reproduce

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.lock
.venv/bin/python -m signalfusion.cli spark-smoke

# Fresh output names preserve existing artifacts.
.venv/bin/python -m signalfusion.cli discover-topics --run exact-reproduction
.venv/bin/python -m signalfusion.cli fetch-research --run strict-20261124 --periods \
  --reuse-acquisition data/bronze/openalex/research/research-20261124/acquisition.json
.venv/bin/python -m signalfusion.cli discover-aliases \
  --acquisition data/bronze/openalex/research/strict-20261124 --run alias-reproduction
.venv/bin/python -m signalfusion.cli developer-mirror \
  --repo-map outputs/tables/github/github_repo_map.csv \
  --mirror-directory data/bronze/gharchive/mirror-strict-20261124 --run developer-reproduction
.venv/bin/python -m signalfusion.cli research-monthly \
  --acquisition data/bronze/openalex/research/strict-20261124 --run research-reproduction
.venv/bin/python -m pytest -q
```

The dependency snapshot was verified on macOS arm64/Python 3.12 with Java 17.
Downloading the pinned model and dependencies needs network access; acquisition
snapshots and model caches remain local and are ignored by Git where large.

## Boundary recorded at completion of Steps 1–12

Step 13 belongs to Rahul: GDELT `media_monthly`. Use the **updated 11-technology,
264-row** files in `outputs/handoff/rahul/`, not the retired 12-technology
template. That boundary is historical: media ingestion, integration and the
analytical pipeline through Step 22 are now complete; see `docs/steps_15_22.md`.
