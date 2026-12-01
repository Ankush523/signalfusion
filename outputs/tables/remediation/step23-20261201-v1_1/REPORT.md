# Step 23 corrections and rebuild

**Known findings are operationally addressed.** Dictionary 1.1.1, research
`remediated-final-20261201`, media `gdelt-v1.6-20261201`, integration/scoring
`remediated-final-20261201`. Independent team review and presentation browser/print
verification are deferred to Ankush, per his explicit instruction.

## What changed

- Five confirmed media false positives are excluded.
- All 13 confirmed research misses now match contextual aliases. Generalized
  vocabulary corrections recover 1,009 records in the acquired topic pool.
- Forty previously counted research records are removed through scope/genre
  exclusions or quarantine. Research becomes **6,821** publications, previously
  5,852. All 21,853 candidates remain in matched/unmatched source records.
- Seventy-one previously counted media URL matches are removed. Media becomes
  **1,187**, previously 1,258. Every excluded/quarantined URL remains auditable.
- Seventeen original unclear research records and four original unclear media
  records are no longer in primary counts. Insufficient evidence is not relabelled
  as confirmed irrelevance. The user can revisit quarantines during team review.
- All 49 previously counted safety-assurance/workflow media records were reviewed
  against the narrowed software scope. General safety services, certification,
  procurement and generic scientific-AI/provenance references are insufficient.
- Publisher metadata was checked for all **1,220** URLs surviving the first
  correction pass. A publication date or consistent month is available for 750;
  470 remain blocked/unavailable/unsupported. No dates are invented for them.

## Timing and genre resolutions

The saved abstract for OpenAlex W7137671096 matches the official AUTOMATA 2016
[conference abstract](https://automata2016.ini.uzh.ch/abstracts.html). It is excluded
from current-window publication counts without assigning a guessed replacement
month. W7204886584 explicitly describes a presentation/talk, so its source label
`article` does not make it eligible. New rules also flag session/workshop programs,
preregistrations and peer-review artifacts.

The [self-parking tutorial](https://trekhleb.dev/blog/2021/self-parking-car-evolution/)
is publisher-dated 2021-09-28. A second [cellular-automaton article](https://scienceblogs.com/startswithabang/2017/09/26/it-from-bit-is-the-universe-a-cellular-automaton-synopsis)
is publisher-dated 2017-09-26. Both are excluded. The broader metadata audit finds
five additional pre-window articles and three dates later than assigned detection
months; the latter are quarantined rather than backfilled. See
[publisher_temporal_corrections.csv](publisher_temporal_corrections.csv).

Publication metadata is read from page-level tags/article JSON-LD before fallback
microdata. This prevents unrelated sidebar dates from overriding the main story.
Conflicting days in the same month retain a verified month without inventing a day.
Current publisher metadata can reflect edits; conflicting historical timing is
quarantined rather than silently rewritten. Media month remains earliest matched
GDELT detection within the window, not publisher month or first-ever appearance.

## Additional review and honest denominators

An additional 85-record assistant sample was selected deterministically after
excluding prior reviewed/correction-development records. It exposed further
issues, so it was used for final correction development and is **not** independent
post-correction validation.

| Source | Reviewed | Correct | Incorrect | Unclear | Precision among decided | Correct/all |
|---|---:|---:|---:|---:|---:|---:|
| Research | 55 | 45 | 4 | 6 | 45/49 = 91.8% | 45/55 = 81.8% |
| Media | 30 | 26 | 3 | 1 | 26/29 = 89.7% | 26/30 = 86.7% |

All 14 incorrect/unclear records in that additional sample are now absent from
primary counts. That does not turn the retained sample into a 100% holdout result.
Original labels and the original 198-record review remain unchanged. No population
accuracy, recall or independent human precision is claimed.

## Rebuild and checks

New source runs feed a fresh PySpark join, Gold/score/media Parquet, exact global
bounds, R/D/M, TMI, calendar three-month changes, Hype Gap, ranking and lead-lag.
The independent numerical replay checks **2,081** values including **429** lag
curves; maximum absolute error is 1.4210854715202004e-14. There are still 264 unique
technology-month rows, 242 known TMI values and 187 defined three-month changes.
The full regression suite passed **116 tests**. Later final-handoff checks are
recorded in completion.json.

The corrected ranking has seven eligible technologies, with two positive changes:
Access control systems (+11.94) and Constraint programming (+0.21). The second is
small and must not be overstated as reliable acceleration. All case studies,
figures, report and presentation are regenerated; between-version comparisons use
each version's own frozen global bounds.

The GH Archive source/cohort is unchanged. Its benchmark remains applicable:
raw files, query plans, 36 trials and checksums are retained. Missing source periods
and mirrored-history event-ID limitations remain explicit.

## Evidence and reproduction

- [Summary and checks](summary.json)
- [Known-finding dispositions](known_findings_checks.csv)
- [Research additions/removals](research_changes.csv)
- [Media changes](media_changes.csv)
- [All safety/workflow media adjudications](media_scope_adjudications.csv)
- [Additional review labels](fresh_review.csv)
- [Review selection protocol](fresh_selection.json)
- [Publisher metadata audit](publisher_dates.csv)
- [Primary-source checks](primary_source_checks.json)
- [Entire project audit](PROJECT_AUDIT.md)

Raw HTML stays in the local ignored Bronze audit folder; the CSV preserves URLs,
metadata outcomes, paths and SHA256 values. Frozen correction files are in
`config/dictionary_versions/v1.1.1/`. Repeat deterministic source builds from the
saved acquisition and publisher audit, not fresh live pages. See the current
report for exact commands. Historical outputs and pre-remediation report/deck
snapshots remain preserved.

## Remaining scientific limits

Publisher metadata is unavailable for part of the corpus. GDELT captures a mix of
news/trade/editorial/blog/press coverage, which exceeds strictly mainstream-only
journalism. Current source metadata, fixed public repository selection and full-
window normalization make this retrospective. Source gaps remain NULL. These
limitations constrain the original research question and are disclosed in the
project audit rather than treated as repaired data. No universal research-first
sequence, causal inference or validated early-prediction claim is established.
