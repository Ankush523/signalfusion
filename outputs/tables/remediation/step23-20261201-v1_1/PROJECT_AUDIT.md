# Full project audit against the exact plan

The exact 28-step computational/reporting method is implemented and checked. Known Step 23 findings have operational dispositions and corrected downstream outputs. Independent team review and presentation browser/print verification are deferred to Ankush by explicit instruction. This does not establish validated early prediction or perfect source coverage.

| Step | Requirement | Evidence/status | Qualifications |
|---|---|---|---|
| 1 | Repository/environment | pyproject.toml, requirements.lock, src/, tests/; full regression suite includes Spark smoke/transform checks. | — |
| 2 | Freeze 24 complete months | config/project.yml: 2024-11 through 2026-10, 24 unique month keys. | — |
| 3 | OpenAlex quarterly topic inputs | Eight original source CSV checksums verified. | Contributor snapshots; not a fresh independently executed global API query. |
| 4 | Eight-quarter table | 36,128 rows independently reconciled against the eight raw exports; missing metadata groups are zero-filled. | — |
| 5 | Volume and sustained growth | Independent exact-rational replay finds 3,406 eligible topics, without a field prefilter. | — |
| 6 | Global Top 50 | All 50 topic IDs/order/year totals independently reproduced from raw exports. | — |
| 7 | Manual shortlist | All 50 candidates have dispositions and reasons; 11 technologies all retain exact Top 50 ranks. | Assistant qualitative review; user independent review deferred. |
| 8 | SentenceTransformer / Chroma alias discovery | Pinned MiniLM revision, 1,272 persistent Chroma records, 631 recorded proposal decisions; embeddings never score activity. | — |
| 9 | Versioned canonical dictionary | Freeze 1.1.1 verifies aliases, context rules, review decisions and immutable version copies. | Sixteen contextual research additions; GitHub/media alias universes unchanged. |
| 10 | Research monthly | 264 keys; counts/institution unions independently reconciled from 21,853 prepared candidates; 6,821 matched publications. | Known unsupported genres/scopes are excluded or quarantined. Available metadata does not certify scientific truth. |
| 11 | Stable GitHub repository map | 47 stable-ID mappings with original review notes and source evidence. | Fixed retrospectively chosen public cohort, not exhaustive adoption coverage. |
| 12 | GH Archive developer monthly | 264 keys; 15,779 observed PushEvents; preserved coverage and original/mirror cross-checks. | June 2025 primary values remain NULL; original event-ID deduplication of the whole mirror cannot be independently verified. |
| 13 | GDELT media monthly | 264 keys; normalized URL uniqueness; 1,187 current matches. All known review findings handled; 1,220 URLs have publisher-date audit outcomes. | Detection month is distinct from publication month. Publisher metadata unavailable for 470 audited URLs; news/trade/blog/press mix is broader than strictly mainstream journalism. |
| 14 | PySpark Gold join | 264 unique technology-month rows; 242 complete source combinations; strict schema/key/source hash validation. | — |
| 15 | Silver/Gold Parquet | Verified feature, media Silver/Gold and score Parquet round trips; source research/developer Parquet retained. | — |
| 16 | Exact global P5/P95 bounds | Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order. | Retrospective full-window normalization; correlations are descriptive, not causal/predictive. |
| 17 | R / D / M | Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order. | Retrospective full-window normalization; correlations are descriptive, not causal/predictive. |
| 18 | TMI | Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order. | Retrospective full-window normalization; correlations are descriptive, not causal/predictive. |
| 19 | 3-Month TMI Change | Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order. | Retrospective full-window normalization; correlations are descriptive, not causal/predictive. |
| 20 | Hype Gap | Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order. | Retrospective full-window normalization; correlations are descriptive, not causal/predictive. |
| 21 | Emerging ranking | Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order. | Retrospective full-window normalization; correlations are descriptive, not causal/predictive. |
| 22 | Lead-lag | Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order. | Retrospective full-window normalization; correlations are descriptive, not causal/predictive. |
| 23 | Matching and analytical validation | Original review preserved; 85 additional records labelled; all confirmed misses recovered and known incorrect/unclear matches excluded or quarantined. Numerical replay and five-tech plots retained. | Assistant review/correction development, not independent holdout accuracy. User independent review deferred. |
| 24 | Case studies | Five regenerated evidence-backed cases, monthly score/change/Hype Gap plots, raw counts, version comparisons and source citations. | — |
| 25 | Spark / Parquet experiment | Two actual input scales, three storage layouts, 36 measured queries, six verified round trips, runtime/storage/input-byte/stage/shuffle evidence. | Local warm-process experiment, not cluster-scale throughput. |
| 26 | Final charts | 17 current PNG/SVG figures cover all technologies, rank, Hype Gap, lags and benchmark. | — |
| 27 | Report | docs/report/signalfusion_report.md and .html regenerate from current inputs and include methods, results, corrections, limitations and evidence. | Generation checked at final handoff; source limitations remain visible. |
| 28 | Presentation | 23-slide self-contained HTML deck regenerates current numerical/figure evidence, notes and source locators using the design accepted by the user. | HTML, not PPTX. Browser/print verification explicitly deferred to user. |

## Goal alignment

The unchanged research question is whether sustained academic growth precedes similar developer/media acceleration. The code performs the planned descriptive comparison and produces transparent ranked outputs, rather than requiring a positive answer. A universal research-first sequence and reliable early identification are not established. Full-window selection/calibration, sparse series and multiple lag searches constrain the answer. The actual media scope exceeds strictly mainstream independent journalism; the report states this rather than implying that claim has been verified.

## Residual limitations, not hidden repairs

- Source gaps remain NULL with observed lower bounds. The missing hours/low-volume periods are not invented.
- Full mirrored-history original event-ID deduplication remains unverified.
- Publisher metadata is available for 750 of 1,220 audited URLs. No date is fabricated for the remaining 470.
- Current metadata and source pages can change; saved inputs, extraction outcomes and checksums support reproducibility.
- Correction-development precision is not independent post-correction accuracy.
- The HTML presentation remains the accepted format; native browser/print review belongs to the user.

The engineering handoff is complete for the specified retrospective method. Final human approval and any claim requiring strictly mainstream-only or prospective validation remain separate from code completion.
