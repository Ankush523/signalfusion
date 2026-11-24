# AGENTS.md — SignalFusion

Read `PROJECT_CONTEXT.md` before making changes.

## Goal

SignalFusion is a research-led Big Data pipeline that:
1. discovers fast-growing OpenAlex topics;
2. manually narrows them to 10–20 technologies;
3. maps those technologies across OpenAlex, GitHub/GH Archive, and GDELT;
4. builds monthly research/developer/media tables;
5. normalizes primary metrics to R/D/M scores;
6. computes TMI, 3-Month TMI Change, and Hype Gap;
7. performs lead-lag analysis;
8. produces ranked outputs, case studies, and Spark performance evidence.

## Frozen formulas

```text
x_log = log(1 + x)

score = 100 * (x_log - P5) / (P95 - P5)
clipped to [0,100]

R = normalized publications
D = normalized PushEvent count
M = normalized unique news articles

TMI = (R + D + M) / 3

TMI_Change_3M = TMI(t) - TMI(t-3)

Hype_Gap = M - (R + D)/2
```

Percentile bounds are global per metric across the selected technologies/reference period, not per technology.

## Core stack

Use:
- Python
- PySpark
- Parquet
- OpenAlex
- GitHub/GH Archive
- GDELT
- SentenceTransformers
- ChromaDB
- Jupyter for exploration only
- Git/GitHub

Do not add Kafka, Airflow, streaming, Bloom filters, or complex lifecycle classification unless explicitly requested.

## Engineering rules

- Put production logic in `src/`.
- Keep notebooks exploratory.
- Separate ingestion, transforms, scoring, and evaluation.
- Use config files for dates, technologies, thresholds, and paths.
- Do not hard-code the final technology list into processing functions.
- Preserve source IDs/provenance.
- Log ambiguous/unmatched records rather than silently dropping them.
- Add tests for formulas and aggregation logic.
- Avoid future leakage.
- Use deterministic transforms where possible.
- Prefer Parquet for Silver/Gold.

## Build order

1. repo/environment
2. OpenAlex topic discovery
3. Top 50 candidate topics
4. manual shortlist
5. Chroma alias discovery
6. canonical dictionary
7. research_monthly
8. GitHub repo map
9. developer_monthly
10. media_monthly
11. Gold monthly table
12. normalization
13. R/D/M
14. TMI
15. 3M TMI Change
16. Hype Gap
17. emerging ranking
18. lead-lag
19. validation
20. case studies
21. performance experiment
22. final visuals/report

## Immediate task

Start with:
- repository skeleton,
- configuration loader,
- Spark smoke test,
- OpenAlex 24-month primary-topic discovery pipeline.

Do not start GH Archive or GDELT until the OpenAlex Top 50 discovery pipeline is working.
