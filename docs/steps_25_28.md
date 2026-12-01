> Historical checkpoint: current corrected sources/results use dictionary v1.1.1. See the [current audit](../outputs/tables/remediation/step23-20261201-v1_1/PROJECT_AUDIT.md) and [active pointer](../outputs/handoff/active_pipeline.json). Earlier counts and review statuses below describe that prior checkpoint.

# Steps 25–28 delivery record

These steps have reviewable artifacts. Scientific conclusions remain provisional:
Step 23's confirmed errors and independent team review are still open. This
checkpoint does not supersede source limitations or certify the scientific
criteria in PROJECT_CONTEXT.md §23.

| Step | Deliverable | Status |
|---|---|---|
| 25 | [Measured Spark benchmark](../outputs/tables/benchmark/step25-20261201/README.md) | Complete, bounded local scaling experiment |
| 26 | [Final figure gallery](../outputs/charts/final/step26-20261201/README.md) | 17 figures, PNG and SVG, visually inspected |
| 27 | [Report](report/signalfusion_report.md), [browser reading version](report/signalfusion_report.html) | Complete review deliverable; conclusions provisional |
| 28 | [Offline browser presentation](presentation/signalfusion_presentation.html), [slide content and notes](presentation/signalfusion_presentation.json) | 23-slide review deck; scientific findings provisional |

## Benchmark evidence

The experiment projects the same eight fields from one real GH Archive hour and
then three real hours: 197,569 and 545,401 records. There is no row replication.
CSV is uncompressed; both Parquet layouts use Snappy. Month is the partition key.
The source hours are November 2024, April 2025 and August 2025. A full aggregation
and a November 2024 selective aggregation count events and distinct repositories
by month/event type. Multiset round trips and result digests agree across layouts.

There are 36 measured queries: two sizes × three layouts × two queries × three
trials. One warmup precedes each layout/query at each size. Deterministic shuffled
orders reduce sequence bias. Timings include DataFrame construction/read planning
and execution, but exclude Spark startup and conversion. Writes are separate,
single observations after source materialization. Filesystem caches are not
flushed; this is a local[2], Spark 3.5.8 experiment, not cluster-scale validation.

At 545,401 records, unpartitioned Parquet has 72.4% smaller data files than CSV,
and its median full scan is 0.209 s versus 0.354 s (1.69× as fast). Month-partitioned
Parquet is slower here: 0.237 s full scan and 0.147 s selective scan versus
0.131 s for selective unpartitioned Parquet. The one-hour CSV full scan is slightly
faster than Parquet. Report measured tradeoffs rather than a universal speedup.

Spark listener task metrics record input bytes, stage/task counts and shuffle
read/write bytes by measured job group. These are task counters, not physical
disk read measurements. Physical plans preserve partition filters, pushed filters
and exchanges. Raw event logs and generated datasets remain in the local ignored
cache; checksummed tables, source metadata and all plans remain in the repository.
Earlier socket/schema-failed folders contain no accepted benchmark evidence.

## Figures and report

The final gallery includes 11 monthly R/D/M/TMI figures, the emerging ranking,
TMI overview, Hype Gap scatter, lead-lag matrix, benchmark runtime and storage.
Hype Gap uses technical activity=(R+D)/2 on x and M on y, with all technology
IDs and a table key in the report. Gray missing-month bands/heatmap cells preserve
unknown coverage. Signed negative maxima and undefined correlations remain visible.

The report documents discovery, shortlist, aliases, source ingestion, formulas,
all ranking/lag results, five linked case studies, precision denominators,
sensitivity, the systems experiment, limitations and reproduction. It links to
underlying source evidence. The HTML reading version uses repository-relative
images; distribute it with the repo. Curated narrative copy describes this frozen
cohort and period; a different scientific baseline requires reviewing that copy.

## Presentation format and checks

Spaces creation tools and the prescribed Artifact Tool PowerPoint runtime were
unavailable in this session. The delivered format is self-contained HTML with
inline SVG figures, native text/tables, speaker notes and source locators. It is
not a PPTX. Open the file in a browser. Arrow keys navigate; N toggles notes;
P opens printing. A dropdown selects any slide. The deck needs no network.

The cover was previewed in Chrome. All 23 slides were inspected through offline
layout proofs generated from the same slide specification, including the actual
figure images and text wrapping with Arial. These are layout proofs, not browser
screenshots. Native browser review of every slide and print pagination are not
claimed. Figure geometry, local links, inline SVG IDs, notes/source presence and
navigation logic were checked separately; the completion record lists evidence.
The existing source-quality brackets remain on analytical slides 2, 9–18.

## Reproduce

```sh
.venv/bin/python -m signalfusion.evaluation.spark_benchmark --config config/benchmark.yml
.venv/bin/python -m signalfusion.evaluation.final_charts --config config/final_outputs.yml
.venv/bin/python -m signalfusion.evaluation.final_report --config config/final_outputs.yml
.venv/bin/python -m pytest -q
```

Use new output/dataset paths in copied configs under config/ to preserve previous
runs, and new report/presentation filenames for alternate deliverables. These
commands reuse existing source snapshots and do not query paid external services.
See [completion.json](../outputs/handoff/steps25_28-20261201/completion.json) for
checks and [active_pipeline.json](../outputs/handoff/active_pipeline.json) for
current paths and scientific review gates.
