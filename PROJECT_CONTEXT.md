# SignalFusion — Full Project Context

## 1. Project identity

**Project:** SignalFusion  
**Course:** CS-GY 6513 Big Data  
**Team:** Ankush Dutta (ad7822), Madeleine Pelli (mep9253), Rahul Radhakrishna (rr5324)

SignalFusion is a **research-led, multi-source Big Data pipeline** for discovering emerging technologies from academic research and then measuring whether developer activity and mainstream media attention subsequently accelerate.

### Frozen research question

> **Can sustained growth in academic research identify emerging technologies before similar acceleration appears in developer activity and mainstream media coverage?**

### One-sentence definition

> **SignalFusion discovers fast-growing technologies from academic research, measures whether developer and media activity subsequently accelerate, and combines those signals into a transparent momentum framework that separates genuine technical emergence from media-driven hype.**

---

## 2. Final project philosophy

The project is intentionally:

- research-led rather than dashboard-led;
- historical and batch-first rather than real-time;
- transparent and interpretable rather than based on opaque ML scoring;
- centered on PySpark because this is a Big Data course;
- backed by Parquet for scalable analytical storage;
- reproducible from code rather than notebook state;
- simple enough to finish, but designed so the same architecture scales to much larger datasets.

### Explicitly excluded from the MVP

Do not make these required dependencies:

- Kafka
- Airflow
- Bloom filters
- real-time streaming
- complex lifecycle classification
- complex weighted source sub-scores
- vector search across every external record

These are stretch goals only after the core pipeline is correct.

---

## 3. Final scope

### Historical window

Use **24 complete months**, split into **8 quarters**. Freeze the exact dates in configuration before implementation. Do not include a partial current month.

### Technology universe

Do not manually choose technologies first.

```text
All OpenAlex primary topics
        ↓
volume + annual-growth + sustained-growth filters
        ↓
Top 50 candidate research topics
        ↓
manual review
        ↓
10–20 identifiable technologies
```

Target roughly 10–15 technologies for the final class implementation unless data quality clearly supports more.

---

## 4. Data sources and responsibilities

### 4.1 OpenAlex

OpenAlex has two jobs:

1. **Discovery:** identify fast-growing research topics over 24 months.
2. **Measurement:** produce monthly research activity for final selected technologies.

Primary research metric:
- monthly publication count

Secondary:
- monthly unique institutions

Optional:
- unique authors
- citations
- topic strength

The initial TMI uses only publication count.

### 4.2 GitHub + GH Archive

Important design choice: **do not classify every GH Archive event semantically.**

First identify relevant repositories using validated aliases against repository:
- name
- description
- topics

Persist stable `repo_id → technology_id` mappings.

Then filter historical GH Archive events using those repo IDs.

Primary developer metric:
- monthly `PushEvent` count

Secondary:
- active repositories

Optional:
- unique developers
- PR events
- Fork events
- Issues events
- Watch/star events only as supplementary analysis

The initial TMI uses only PushEvent count.

### 4.3 GDELT

GDELT is the media-attention source.

Critical rule:

> **Count distinct normalized article URLs, not raw GDELT rows.**

Primary media metric:
- monthly unique news articles

Secondary:
- monthly distinct news sources

Optional:
- average tone

The initial TMI uses only unique article count.

### 4.4 SentenceTransformers + ChromaDB

ChromaDB supports **terminology discovery and validation**, not final scoring.

For each shortlisted technology:
- gather representative OpenAlex titles, abstracts, topic descriptions, keywords, related terms;
- generate embeddings with SentenceTransformer;
- index them in ChromaDB;
- use semantic similarity to propose aliases/synonyms;
- manually approve or reject aliases;
- write the canonical technology dictionary.

---

## 5. Technology discovery methodology

### 5.1 OpenAlex topic counting

Use **primary OpenAlex topics** for discovery.

For each topic:
- count papers in each of 8 quarters;
- Year 1 = Q1–Q4;
- Year 2 = Q5–Q8.

### 5.2 Annual growth

```text
Growth % = ((Year2 - Year1) / Year1) * 100
```

### 5.3 Minimum-volume filters

A topic initially qualifies only if:

```text
Year1 publications >= 50
Year2 publications >= 100
Year2 > Year1
```

Thresholds may be changed only if the resulting candidate set is clearly unusable; any change must be documented.

### 5.4 Sustained-growth rule

Compare:

```text
Q5 vs Q1
Q6 vs Q2
Q7 vs Q3
Q8 vs Q4
```

Require:

```text
at least 3 of 4 comparisons > 0
```

### 5.5 Top 50 output

Sort qualifying topics by annual growth descending and retain the Top 50.

Suggested columns:

```text
topic_id
topic_name
year1_pubs
year2_pubs
growth_pct
q1_yoy_growth
q2_yoy_growth
q3_yoy_growth
q4_yoy_growth
positive_yoy_quarters
```

### 5.6 Manual shortlist

Remove:
- broad scientific disciplines;
- diseases/medical conditions;
- observational phenomena;
- overlapping/duplicate topics;
- topics too vague to map consistently across GitHub and GDELT.

Final result: 10–20 canonical technologies.

---

## 6. Canonical technology dictionary

Create:

```text
technology_dictionary.csv
```

Suggested schema:

```text
technology_id
canonical_name
alias
source_scope
approved
notes
```

Example:

```text
T001,Retrieval-Augmented Generation,RAG,all,yes,accepted acronym
T001,Retrieval-Augmented Generation,retrieval augmented generation,all,yes,canonical phrase
T001,Retrieval-Augmented Generation,retrieval system,gdelt,no,too broad
```

### Alias normalization rules

1. lowercase;
2. Unicode normalize;
3. punctuation → spaces;
4. collapse whitespace;
5. exact/token matching before regex;
6. ambiguous aliases require context;
7. preserve matched alias and source record ID for auditability;
8. never silently invent new canonical technologies during ingestion.

---

## 7. Final monthly source tables

All core source tables use:

```text
technology_id + month
```

### 7.1 `research_monthly`

```text
technology_id STRING
month DATE
publication_count LONG
unique_institutions LONG
unique_authors LONG OPTIONAL
citation_count LONG OPTIONAL
```

Core score metric: `publication_count`.

### 7.2 `developer_monthly`

```text
technology_id STRING
month DATE
push_events LONG
active_repositories LONG
unique_developers LONG OPTIONAL
pull_request_events LONG OPTIONAL
fork_events LONG OPTIONAL
issue_events LONG OPTIONAL
watch_events LONG OPTIONAL
```

Core score metric: `push_events`.

### 7.3 `media_monthly`

```text
technology_id STRING
month DATE
unique_articles LONG
distinct_sources LONG
avg_tone DOUBLE OPTIONAL
```

Core score metric: `unique_articles`.

---

## 8. Unified Gold table

Join all three monthly tables on:

```text
technology_id + month
```

Create:

```text
technology_monthly_features
```

Core columns:

```text
technology_id
month
publication_count
unique_institutions
push_events
active_repositories
unique_developers
unique_articles
distinct_sources
avg_tone
```

Rules:
- create a complete technology × month calendar;
- missing activity counts become explicit zeroes;
- do not silently drop months;
- store as Parquet;
- this is the core Gold analytical table.

---

## 9. Storage layout

Use simplified Bronze / Silver / Gold.

### Bronze
Raw/minimally parsed source data.

```text
data/bronze/openalex/
data/bronze/gharchive/
data/bronze/gdelt/
```

### Silver
Cleaned and technology-matched data.

```text
data/silver/openalex_tech_mentions/
data/silver/github_repo_map/
data/silver/github_events/
data/silver/gdelt_tech_mentions/
```

### Gold
Analytics-ready data.

```text
data/gold/research_monthly/
data/gold/developer_monthly/
data/gold/media_monthly/
data/gold/technology_monthly_features/
data/gold/technology_scores/
```

Use Parquet for Silver and Gold.

---

## 10. Final scoring methodology

The core index intentionally uses one primary metric per source.

### 10.1 Core metrics

```text
Research  = monthly publication_count
Developer = monthly push_events
Media     = monthly unique_articles
```

### 10.2 Log transform

For each metric:

```text
x_log = log(1 + x)
```

### 10.3 Fixed global percentile normalization

For each metric compute one global reference range across **all selected technologies and all months in the reference period**:

```text
P5  = 5th percentile
P95 = 95th percentile
```

Do not normalize independently per technology.

Normalize:

```text
score = 100 * (x_log - P5) / (P95 - P5)
```

Clip to `[0,100]`.

Final component scores:

```text
R = normalized publications
D = normalized PushEvent count
M = normalized unique article count
```

---

## 11. Technology Momentum Index

```text
TMI = (R + D + M) / 3
```

Interpretation:

> Current combined activity across research, developer, and media signals.

TMI itself is not an emergence score; mature technologies can also have high TMI.

---

## 12. Three-Month TMI Change

```text
TMI_Change_3M = TMI(t) - TMI(t-3)
```

Use the name **3-Month TMI Change**, not percentage growth.

Interpretation:

> Is technology momentum accelerating or slowing?

This is the primary ranking metric for emergence.

---

## 13. Hype Gap

```text
Hype_Gap = M - ((R + D) / 2)
```

Positive:
- media activity is ahead of technical activity;
- possible hype / attention running ahead of substance.

Negative:
- research/developer activity is ahead of media;
- possible under-recognized technical momentum.

---

## 14. Emerging-technology ranking

Initial rule:

```text
Current TMI >= 30
```

Then rank descending by:

```text
3-Month TMI Change
```

Always report:

```text
Technology
Current TMI
3-Month TMI Change
R
D
M
Hype Gap
```

This answers:

> Which technologies already have meaningful activity and are accelerating fastest now?

---

## 15. Lead-lag analysis

For every technology evaluate monthly lags `k = 0..12`:

```text
corr(R_t, D_t+k)
corr(R_t, M_t+k)
corr(D_t, M_t+k)
```

Report:
- Research → Developer lag
- Research → Media lag
- Developer → Media lag

The lag with maximum correlation is a descriptive result, not proof of causation. Always visually inspect the time series too.

---

## 16. Validation

### 16.1 Matching quality

Manually inspect representative matches from:
- OpenAlex;
- GitHub repository mapping;
- GDELT.

Report sample precision, e.g.:

```text
94 correct / 100 reviewed = 94% sample precision
```

Log ambiguous aliases and exclusion rules.

### 16.2 Analytical validation

Choose ~3–5 technologies.

Plot monthly:

```text
R
D
M
TMI
Hype Gap
```

Interpret:
- which signal moved first;
- whether research led developers;
- whether media lagged or ran ahead;
- whether momentum looks technically grounded or hype-heavy.

---

## 17. Big Data systems experiment

This is required to make the project clearly a Big Data project.

At minimum compare:

```text
raw JSON/CSV vs Parquet
```

Ideally also:

```text
unpartitioned vs partitioned by month/source
```

Measure:
- runtime;
- storage size;
- bytes read if observable;
- Spark stages;
- shuffle behavior.

The final report should explain why the chosen storage/layout improves scalability.

---

## 18. Final outputs

### Emerging ranking

```text
Technology | Current TMI | 3M Change | R | D | M | Hype Gap
```

### Technology time series

Monthly plots of:

```text
R, D, M, TMI
```

### Hype Gap visualization

Recommended axes:

```text
x = Technical Activity = (R + D) / 2
y = Media Activity = M
```

### Lead-lag results

```text
Research → Developer
Research → Media
Developer → Media
```

### Case studies

3–5 technologies with charts, evidence, and interpretation.

### Engineering benchmark

Spark runtime / Parquet / partitioning comparison.

---

## 19. Final technical stack

Core:

```text
OpenAlex
GitHub / GH Archive
GDELT
Python
SentenceTransformers
ChromaDB
PySpark
Parquet
Jupyter
GitHub
Matplotlib / Plotly
```

Stretch-only:

```text
Kafka
Airflow
Bloom filters
streaming
complex lifecycle classification
```

---

## 20. Recommended repository structure

```text
signalfusion/
│
├── README.md
├── requirements.txt
│
├── config/
│   ├── project.yml
│   ├── technologies.yml
│   └── paths.yml
│
├── src/
│   └── signalfusion/
│       ├── discovery/
│       │   ├── openalex_topics.py
│       │   └── rank_topics.py
│       ├── matching/
│       │   ├── embeddings.py
│       │   ├── chroma_aliases.py
│       │   └── entity_match.py
│       ├── ingest/
│       │   ├── openalex.py
│       │   ├── github_repos.py
│       │   ├── gharchive.py
│       │   └── gdelt.py
│       ├── transform/
│       │   ├── research_monthly.py
│       │   ├── developer_monthly.py
│       │   ├── media_monthly.py
│       │   └── build_gold.py
│       ├── scoring/
│       │   ├── normalize.py
│       │   ├── tmi.py
│       │   ├── hype_gap.py
│       │   └── lead_lag.py
│       └── evaluation/
│           ├── matching_quality.py
│           └── spark_benchmark.py
│
├── notebooks/
│   └── exploration/
├── tests/
├── data/
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── outputs/
│   ├── tables/
│   ├── charts/
│   └── case_studies/
└── docs/
    ├── architecture/
    ├── report/
    └── presentation/
```

Production logic should live in `src/`, not only in notebooks.

---

## 21. Exact build order

Follow this dependency chain:

```text
1. Create repo and environment
2. Freeze date range
3. Pull OpenAlex topic counts
4. Build 8-quarter topic table
5. Apply growth and volume filters
6. Produce Top 50 topics
7. Manually shortlist 10–20 technologies
8. Run ChromaDB alias discovery
9. Freeze technology_dictionary.csv
10. Build OpenAlex research_monthly
11. Identify GitHub repositories
12. Build GH Archive developer_monthly
13. Build GDELT media_monthly
14. Join all three with PySpark
15. Save technology_monthly_features in Parquet
16. Calculate global P5/P95 bounds
17. Compute R / D / M
18. Compute TMI
19. Compute 3-Month TMI Change
20. Compute Hype Gap
21. Rank emerging technologies
22. Run lead-lag analysis
23. Validate matches
24. Produce case studies
25. Run Spark / Parquet benchmark
26. Build final charts
27. Write report
28. Build presentation
```

Do not build the dashboard before the scoring pipeline works.

---

## 22. Team ownership

Ownership updated by Ankush on November 24, 2026. The methodology and other
project requirements remain unchanged.

### Ankush Dutta (ad7822)

Own:
- GitHub repository identification;
- GH Archive pipeline;
- developer metrics;
- PySpark integration;
- unified monthly Gold table;
- normalization;
- TMI;
- 3-Month TMI Change;
- Hype Gap;
- lead-lag analysis;
- Spark/Parquet performance experiment;
- final system integration.

### Madeleine Pelli (mep9253)

Own:
- OpenAlex discovery;
- Top 50 topic-growth analysis;
- candidate review;
- OpenAlex monthly research metrics;
- business interpretation.

### Rahul Radhakrishna (rr5324)

Own:
- GDELT pipeline;
- monthly media metrics;
- ChromaDB / alias support;
- visualization support.

### Joint

Review:
- final technology shortlist;
- alias dictionary;
- case studies;
- limitations;
- conclusions;
- report;
- presentation.

---

## 23. Definition of done

The project is complete only when:

- OpenAlex discovery is reproducible from code.
- Top 50 topic table is generated automatically.
- Final shortlist has documented inclusion/exclusion reasoning.
- Alias dictionary is versioned and manually validated.
- All three source pipelines produce monthly technology-level tables.
- Unified Gold table contains exactly one row per technology-month.
- P5/P95 normalization bounds are frozen and documented.
- R/D/M scores reproduce identically from the same input.
- TMI, 3M Change, and Hype Gap reproduce identically.
- Lead-lag results exist for every technology with enough history.
- Matching-quality precision is reported.
- At least one Spark/Parquet scaling experiment is completed.
- Case studies reference underlying source evidence.
- README explains how to reproduce the pipeline.
- Final report and presentation use code-generated outputs.

---

## 24. Rules for Cursor / Codex

1. Do not redesign the project unless explicitly asked.
2. Treat this document as the current source of truth.
3. Do not add Kafka/Airflow/streaming to the MVP unless explicitly requested.
4. Keep dates, thresholds, technologies, and paths configurable.
5. Do not hard-code the final technology list in processing code.
6. Keep ingestion, transformation, scoring, and evaluation separate.
7. Prefer PySpark for pipeline-scale transforms.
8. Use Parquet for analytical storage.
9. Write reusable modules/functions, not giant notebooks.
10. Add tests for every non-trivial formula.
11. Never silently discard unmatched/ambiguous records; log them.
12. Avoid future-data leakage in historical analysis.
13. Do not use present-day citation counts to make historical timing claims without documenting the limitation.
14. Make every final score explainable from source metrics.
15. Preserve source IDs and provenance wherever possible.

---

## 25. Immediate next task

Start only with:

### Step 1 — Repository / environment
- create the repository skeleton;
- create configuration loader;
- create requirements/environment;
- create Spark smoke test.

### Step 2 — OpenAlex discovery pipeline
- obtain 24 complete months of primary-topic publication counts;
- produce 8-quarter counts;
- apply volume and sustained-growth filters;
- generate the Top 50 candidate-topic table.

**Do not begin GH Archive or GDELT until the OpenAlex discovery pipeline works end to end.**

---

## 26. Current implementation checkpoint

Steps 1–22 in §21 are implemented. The scope remains 11 technologies selected
strictly from the corrected global Top 50, dictionary v1.0.0, and 24 complete
months (November 2024–October 2026). Prior cohorts and outputs remain history.
Steps 1–12 evidence and source limitations are in `docs/steps_1_12.md`.

Rahul's corrected v1.4 raw exports were received December 1, 2026, archived with
checksums and replayed. The active media CSV now uses `gdelt-v1.4-20261201`:
5,714 candidates, 1,258 counted article matches, and 264 monthly rows. The 11 new
matches have an assistant review, including two borderline SF017 records requiring
team attention. The fresh Step 14 run is `strict-media-v1.4-20261201`.

The active analytical run is `momentum-20261201-v2`. Steps 15–22 produced verified
features/media/scores Parquet, frozen exact global P5/P95 bounds, R/D/M, TMI,
3-Month TMI Change, Hype Gap, the October 2026 ranking, and 429 lag correlations
with 33 summaries. Diagnostic plots for all technologies were visually inspected.
All 101 tests passed; an independent numerical replay checked 2,081 values.
See `docs/steps_15_22.md` and `outputs/handoff/active_pipeline.json` for evidence,
paths, reproduction, and interpretation. An earlier failed analytics attempt is
explicitly marked incomplete and is not an active dataset.

Known source gaps remain NULL: June 2025 developer and June/July 2025 media
metrics. There are 242 fully observed TMI rows and 187 defined three-month changes.
The ranking uses TMI >=30 exactly as planned: six technologies qualify, but only
Access control systems has a positive current three-month change. Negative changes
are retained in rank order, not described as acceleration.

Step 23 assistant review has been performed and has open findings. All 198
queued records were reviewed: 52/55 counted research matches supported with
three unclear, 47/47 repository mappings supported, and 32/41 media matches
supported with five incorrect and four unclear. A separate 55-record excluded
research spot check found 13 semantically relevant misses; this is not a recall
estimate. Timing/genre anomalies were also flagged. Five technologies have
reviewed R/D/M/TMI/Hype Gap validation plots. All 104 current tests pass.

See `outputs/tables/validation/step23-20261201/REPORT.md` for label provenance,
precision denominators, exact proposed media exclusions and follow-up work.
The dictionary, active source tables and baseline analytics remain unchanged;
confirmed matching errors and temporal-validity questions need remediation
before definitive case-study/report conclusions. Independent human/team review
is not claimed complete; its queues remain in `outputs/handoff/step23_review/`.
Full-window technology selection/calibration and current source metadata make
this a retrospective analysis, not prospective prediction or causal evidence.
Step 24 has five provisional case studies in
`outputs/case_studies/step24-20261201/README.md`, covering multi-agent systems,
evolutionary algorithms, access control systems, scientific workflow systems,
and mathematical information retrieval. Each includes a monthly R/D/M, TMI,
3-Month TMI Change and Hype Gap chart, numeric evidence, reviewed source examples,
lead-lag interpretation and explicit source limitations. Counterfactual checks
remove the five confirmed media false positives and then one publisher-confirmed
2021 article, without changing active source tables, bounds or scores. The latter
changes evolutionary algorithms' R→M lag peak from eight to ten months; workflow
systems' recent change remains negative after exclusions. These are sensitivity
checks, not remediation or independent validation. All five figures were inspected;
107 tests pass. Configuration and generator are `config/case_studies.yml` and
`src/signalfusion/evaluation/case_studies.py`.

Steps 25–28 have review deliverables, recorded in `docs/steps_25_28.md`:

- Step 25: `outputs/tables/benchmark/step25-20261201/`, comparing CSV,
  unpartitioned Parquet and month-partitioned Parquet on 197,569 and 545,401 real
  GH Archive events. Thirty-six measured trials include Spark task input bytes,
  stages and shuffle metrics. Result digests and record-multiset round trips
  agree. The larger full-scan Parquet median is 0.209 s versus 0.354 s for CSV;
  storage is 72.4% smaller. Partitioning is slower here. This is a local warm
  process experiment, not cluster-scale validation.
- Step 26: `outputs/charts/final/step26-20261201/`, 17 inspected PNG/SVG figures
  covering all 11 technologies, ranking, Hype Gap, lags and benchmark evidence.
- Step 27: `docs/report/signalfusion_report.md` and its HTML reading version,
  with methods, results, validation, case studies, systems experiment, limitations
  and evidence/reproduction links.
- Step 28: `docs/presentation/signalfusion_presentation.html`, a self-contained
  23-slide browser presentation with inline SVG evidence, notes and citations.
  Spaces creation and the prescribed PowerPoint runtime were unavailable, so
  this deliverable is HTML, not PPTX. The cover was previewed in Chrome; all
  slides have inspected offline layout proofs. Full native browser/print review
  is not claimed.

All 110 tests pass, with navigation, links, manifests and artifact checks recorded
in `outputs/handoff/steps25_28-20261201/completion.json`. The active source tables
and scores remain unchanged. The computational/reporting sequence through 28 is
delivered for review; the scientific definition of done remains conditional on
resolving Step 23 findings and independent team validation.
