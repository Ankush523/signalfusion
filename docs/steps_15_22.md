> Historical checkpoint: current corrected sources/results use dictionary v1.1.1. See the [current audit](../outputs/tables/remediation/step23-20261201-v1_1/PROJECT_AUDIT.md) and [active pointer](../outputs/handoff/active_pipeline.json). Earlier counts and review statuses below describe that prior checkpoint.

# Steps 13–22 — active analytical checkpoint

Uses the exact build order in PROJECT_CONTEXT.md §21. The current analytical run
is `outputs/tables/analytics/momentum-20261201-v2/`; `active_pipeline.json` in
`outputs/handoff/` identifies the active data and outputs. The earlier
`momentum-20261201` attempt is explicitly marked incomplete, not an analysis run.

## Completion and evidence

| Step | Delivered result |
| --- | --- |
| 13 | v1.4 media table promoted to the active CSV; 264 rows, 1,258 observed counted article matches |
| 14 | Fresh PySpark join `strict-media-v1.4-20261201`; 264 rows; all original source fields preserved |
| 15 | Verified Snappy Parquet for unified features; corrected media Silver/Gold also persisted |
| 16 | One frozen global P5/P95 pair per log-transformed primary metric |
| 17 | R/D/M scores for every known primary observation, clipped to [0,100] |
| 18 | Equal-weight TMI; unknown components propagate to unknown TMI |
| 19 | Exact-calendar 3-Month TMI Change; no row-offset compression across gaps |
| 20 | Hype Gap = M − (R+D)/2 |
| 21 | October 2026 ranking using TMI ≥30 and descending 3-Month TMI Change |
| 22 | 429 lag correlations, 33 pair summaries, diagnostic plots, and assistant visual inspection |

Step 23 independent matching validation remains open. Steps 24–28 (case studies,
benchmark, final charts/report/presentation) are not claimed complete. The two
new diagnostic plots support Step 22 and do not replace final report figures.

## Storage and provenance

Parquet datasets for run `momentum-20261201-v2` are under:

- `data/gold/technology_monthly_features/`
- `data/gold/technology_scores/`
- `data/gold/media_monthly/`
- `data/silver/gdelt_tech_mentions/`

Each corresponding JSON storage manifest records schema, row count, file hashes
and byte sizes. Reading the Parquet back reproduced all values and NULLs exactly;
comparison ignores ordering and Parquet's nullable-field metadata. Month is DATE,
counts are LONG, scores are DOUBLE, and coverage flags remain available.

This is an unpartitioned baseline for the small monthly dataset. No performance
improvement is claimed; raw/Parquet and partitioning measurements belong to
Step 25. Spark's RFC4180 reader handles embedded quotes and newlines in titles.
Source CSVs, article/work/repository IDs, the raw v1.4 snapshot, and review decisions
are retained; the feature key remains technology_id + month.

## Frozen normalization and missingness

The reference is November 2024–October 2026 across all 11 selected technologies.
Exact continuous linear percentiles of log1p(non-null primary counts) are used.
The JSON bounds artifact is written once per immutable run, then read back for
application. Bounds are global per metric, never fitted separately per technology.

| Component | Known reference rows | P5 (log units) | P95 (log units) |
| --- | ---: | ---: | ---: |
| R | 264 | 0 | 4.3246922554156395 |
| D | 253 | 0 | 5.472059959331901 |
| M | 242 | 0 | 3.736464740704415 |

Unknown primary counts never become zero. All 264 rows remain present, with:
11 NULL D scores; 22 NULL M/TMI/Hype Gap values; 77 NULL three-month changes.
The latter includes the first three months and missing current/prior endpoints.
Optional December 2025 fork-count warnings do not invalidate primary D scores.

Full-window discovery, present-day metadata and this calibration are retrospective.
They support descriptive historical comparisons, not leakage-free point-in-time
forecasting or proof that a technology could have been selected earlier.
Prospective claims would require a separately specified historical/holdout design.

## Ranking interpretation

There are six technologies above TMI 30 in October 2026. Access control systems
ranks first: TMI 61.74, 3-Month TMI Change +12.07 points. The other five eligible
technologies have negative changes. The frozen rule ranks them but does not make
them accelerating technologies. No extra positive-growth filter was invented.

See `emerging_ranking.csv` for eligible records and `ranking_audit.csv` for every
technology, including exclusion reasons. Names are loaded from configuration.

## Lead-lag interpretation and visual review

For each technology the pipeline evaluates corr(R_t,D_(t+k)), corr(R_t,M_(t+k)),
and corr(D_t,M_(t+k)) for k=0..12. Pairs align by calendar month. Unknown values
are excluded pairwise, never compressed, interpolated or zero-filled. Each result
reports its valid pair count and variance. At least eight pairs are required.
Constant series have NULL correlations; the selected peak maximizes signed
correlation, not its absolute value. Exact ties prefer the shorter lag.

All 33 technology/source-pair summaries remain present: 22 positive descriptive
lagged peaks, four contemporaneous peaks, three without positive association,
and four without any valid lag (constant zero media series for SF016/SF019).
A positive peak is not a significance test. Different lags use different samples;
13 searched lags, 24 months, clipping and shared trends can generate apparent peaks.

The monthly-score and lag-profile plots for all 11 technologies were inspected:

| Technology | Inspection note |
| --- | --- |
| Cellular automata | Research generally rises while developer/media activity is intermittent; R→D has no positive peak. |
| Multi-agent systems | High scores saturate near 100 late in the window; strongest R→M association is contemporaneous. |
| Constraint programming | Developer scores are high but variable; sparse media and a boundary R→D peak limit interpretation. |
| Evolutionary algorithms | Research/developer trajectories diverge over much of the window; the R→D peak is at the 12-month boundary. |
| Quasicrystalline materials | Developer/media bursts are sparse and research clips late; peaks can be driven by isolated months. |
| AI planning | Only one counted media article; correlations involving M are highly sensitive to that single month. |
| Access control systems | October media rises and TMI change is positive; R→D peak at 12 months is a window-boundary result, not a robust lead estimate. |
| Cognitive computing | M is constant zero; both media-related lag summaries correctly remain undefined. |
| Safety assurance tooling | All sources vary with sharp media bursts; engineering/tooling scope still needs team review. |
| Scientific workflow systems | Research rises while developer activity trends down; R→D stays negative despite a positive R→M peak. |
| Mathematical information retrieval | Sparse research and zero media; media-related lags are undefined. |

These are assistant observations, not independent team validation or case-study
conclusions. The gray June/July 2025 coverage band creates genuine line breaks.

## Verification

All 101 repository tests passed, including eight new scoring/storage checks.
An independent Python scalar implementation checked 2,081 values, all 429 lag
correlations, ranking eligibility/order, percentiles and calendar endpoints.
The maximum absolute numerical difference was 2.85e-14. See
`independent_verification.json`, `validation.json`, and the Parquet manifests.
This validates computation; it does not validate every source match.

## Reproduce

Install the pinned environment from `requirements.lock` (now includes the
`analysis` extra and Matplotlib). Use fresh run names to preserve prior outputs.

```bash
.venv/bin/python -m signalfusion.transform.build_gold --run integration-reproduction
# The checked-in analytics config uses the frozen active integration directory.
.venv/bin/python -m signalfusion.scoring.pipeline --config config/analytics.yml --run analysis-reproduction
.venv/bin/python -m signalfusion.evaluation.verify_analytics \
  --analysis outputs/tables/analytics/analysis-reproduction \
  --integration outputs/tables/integration/strict-media-v1.4-20261201
.venv/bin/python -m signalfusion.evaluation.lead_lag_plots \
  --analysis outputs/tables/analytics/analysis-reproduction \
  --output outputs/charts/lead_lag/analysis-reproduction
.venv/bin/python -m pytest -q
```

`config/analytics.yml` freezes paths, reference dates, quantile method, ranking
threshold/as-of month, lag range, minimum valid pairs, and Spark settings.

## Next: Step 23

Update: the assistant source/analytical review has been performed and is
documented in `outputs/tables/validation/step23-20261201/REPORT.md`. Matching and
temporal-validity findings remain open; these baseline results are not approved
as independently validated scientific conclusions. The queues below are still
available for independent human review.

`outputs/handoff/step23_review/` contains 110 research review records (55 matched,
55 unmatched spot checks), all 47 repository mappings, and 41 matched media
records. Decisions are intentionally blank for independent team review. The
README explains precision denominators, unclear/pending records, and why an
unmatched spot check does not estimate recall. Only after this review should
matching quality be described as independently validated in the report.
