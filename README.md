# SignalFusion

Research-led technology discovery and retrospective comparison of research,
public developer activity and media attention. Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
for the unchanged research question, frozen formulas and exact 28-step plan.

The **corrected dictionary is v1.1.1**. The cohort remains 11 technologies selected
strictly from the corrected global Top 50, November 2024–October 2026.

| Current deliverable | Location |
|---|---|
| Step 23 correction report | [Findings and actions](outputs/tables/remediation/step23-20261201-v1_1/REPORT.md) |
| Full 28-step audit | [Plan evidence and limitations](outputs/tables/remediation/step23-20261201-v1_1/PROJECT_AUDIT.md) |
| Research | [6,821 publications, 264 monthly rows](outputs/tables/research/research_monthly.csv) |
| Developer | [15,779 observed PushEvents, 264 rows](outputs/tables/github/developer_monthly.csv) |
| Media | [1,187 URL matches, 264 rows](outputs/tables/media/media_monthly.csv) |
| Gold / scores / ranking / lags | [Current run pointer](outputs/handoff/active_pipeline.json) |
| Five corrected case studies | [Cases and evidence](outputs/case_studies/step24-remediated-20261201/README.md) |
| Final figures | [17 PNG/SVG figures](outputs/charts/final/step26-remediated-20261201/README.md) |
| Report | [Markdown](docs/report/signalfusion_report.md), [browser reading version](docs/report/signalfusion_report.html) |
| Presentation | [23-slide offline HTML deck](docs/presentation/signalfusion_presentation.html) |
| Spark experiment | [36 measured queries](outputs/tables/benchmark/step25-20261201/README.md) |

All five original media false positives are excluded and all 13 confirmed research
misses are recovered. Known unsupported records are excluded or quarantined with
provenance. Corrected source tables feed fresh joins, Parquet, global bounds,
scores, rankings, lags, cases and reporting. Previous versions remain preserved.
The full test and verification record is in
[completion.json](outputs/handoff/remediated-final-20261201/completion.json).

The corrected ranking has seven eligible technologies and two positive recent
changes: Access control systems (+11.94) and Constraint programming (+0.21).
Independent Python calculations reproduce 2,081 numerical values and all 429 lag
curves. The pipeline uses zero for known covered absence and NULL for unknown
source coverage. Do not interpret the small positive change as proven acceleration.

The benchmark compares actual 197,569/545,401-event input scales in CSV,
unpartitioned Parquet and month-partitioned Parquet. The larger Parquet full scan
is 1.69× as fast as CSV and uses 72.4% less storage in this local warm-process run.
Partitioning is slower here; the evidence does not claim universal speedups.

Independent team review and presentation browser/print verification are deferred
to Ankush by explicit instruction. Arrow keys navigate the HTML deck; N toggles
speaker notes and P opens printing. The pipeline maintains HTML, not a separately
exported PPTX. Source gaps, mirror event-ID limits, unavailable publisher dates,
retrospective calibration and broader-than-mainstream media scope remain disclosed.
The method does not establish validated early prediction or causal relationships.

Production logic is in `src/signalfusion/`; dates/paths/thresholds/dictionaries
are under `config/`; notebooks remain exploratory. Silver/Gold use Parquet.

## Reproduction

Use the pinned Python/Java environment in requirements.lock and the analysis
extra for Matplotlib. [The report](docs/report/signalfusion_report.md) includes
source-build and reporting commands. [Steps 1–12](docs/steps_1_12.md) document
initial discovery/model setup, and [the final delivery record](docs/steps_25_28.md)
describes benchmark and presentation checks. Use new run paths/config copies to
preserve completed artifacts. Deterministic rebuilds reuse frozen snapshots and
publisher-date evidence; new live polling requires a new review/evidence version.

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m signalfusion.evaluation.verify_analytics \
  --analysis outputs/tables/analytics/remediated-final-20261201 \
  --integration outputs/tables/integration/remediated-final-20261201
```
