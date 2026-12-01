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

Coverage clarification: zero means known absence in a covered source month.
Incomplete or unavailable source acquisition remains NULL, with observed lower
bounds retained. Never zero-fill unknown source activity.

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

The exact 28-step method in §21 is implemented and the known Step 23 findings
have been operationally addressed. The current dictionary is **v1.1.1**; scope is
still the same 11 technologies from the corrected global Top 50 and November
2024–October 2026. Historical dictionaries, outputs and pre-correction report/deck
snapshots remain preserved. Source evidence and the step-by-step audit are in
`outputs/tables/remediation/step23-20261201-v1_1/`.

Current runs:

- Research: `outputs/tables/research/remediated-final-20261201/`, **6,821**
  publications from 21,853 acquired candidates. Sixteen contextual aliases recover
  all 13 confirmed misses and 1,009 records in total. Forty previously counted
  records are excluded/quarantined for genre/scope/timing findings.
- Developer: `outputs/tables/github/developer_monthly.csv`, unchanged **15,779**
  observed PushEvents across 47 stable-ID mappings. GitHub aliases/cohort are
  unchanged; the retained source run keeps its original provenance/version.
- Media: `outputs/tables/media/gdelt-v1.6-20261201/`, **1,187** counted matches
  from the same 5,714 raw candidates. Seventy-one formerly counted URL matches
  are excluded by article, scope or temporal checks. Every original confirmed
  false positive is absent from primary counts.
- Integration and analytics: `remediated-final-20261201` under their table
  directories. All 264 keys remain; 242 TMI values and 187 three-month changes
  are defined. New global exact P5/P95 bounds are frozen for this version.
- Case studies: `outputs/case_studies/step24-remediated-20261201/`, five rebuilt
  cases with source evidence and previous-version comparisons using each
  version's own bounds.
- Final figures: `outputs/charts/final/step26-remediated-20261201/`, 17 PNG/SVG
  figures. Report and 23-slide HTML presentation are regenerated at their
  canonical paths under `docs/report/` and `docs/presentation/`.

The corrected emerging ranking has seven eligible technologies. Access control
systems (+11.94) and Constraint programming (+0.21) have positive current
three-month changes. The latter is small, not proof of reliable acceleration.
An independent Python replay verifies 2,081 values including all 429 lag curves,
with maximum absolute error 1.4210854715202004e-14. Source CSV aggregates and
Parquet are checked; the full regression suite and final artifact checks are
recorded in `outputs/handoff/remediated-final-20261201/completion.json`.

The original 198-record validation remains unchanged. A further 85-record
assistant development review found 14 incorrect/unclear records, all now removed
from primary counts. This is not an independent post-correction holdout. Known
uncertainties are quarantined and logged rather than guessed relevant. The
publisher metadata audit covers all 1,220 URLs counted at the first correction
pass: 750 have a supported date/month, 470 remain unavailable/unsupported.
Pre-window articles are excluded and contradictory timing quarantined. Detection
month is not publisher month or first-ever discovery; no date is invented.

The Step 25 benchmark is retained because its raw data are unchanged: 197,569 vs
545,401 real events, three layouts and 36 measured queries. Larger unpartitioned
Parquet uses 72.4% less storage and is 1.69× as fast as CSV for the full scan in
this local run. Month partitioning is slower here. See `docs/steps_25_28.md`.

Ankush explicitly deferred **independent team review** and **presentation browser/
print verification** to himself. The approved HTML presentation design is retained;
only its data/content are refreshed. A separately present PowerPoint file is not
the maintained pipeline-generated deck. `active_pipeline.json` points to the
current HTML, source tables, frozen bounds and scoring artifacts.

## 27. Goal-alignment boundary after corrections

The implementation performs the exact planned retrospective discovery, scoring,
ranking, lag, validation, case-study and systems experiment workflow. It does not
require a positive answer to the research question. The current evidence does
not establish a universal research-first sequence or validated early prediction.
Full-window selection/calibration, fixed current public-repository mappings,
sparse signals and only 24 observations constrain interpretation. Hype Gap is a
proxy, not proof of genuine emergence, research quality, adoption or valuation.

The actual GDELT scope includes news/trade/editorial/blog/press coverage and is
broader than strictly mainstream independent journalism. Publisher metadata is
not available for every URL. June 2025 developer and June/July 2025 media source
gaps remain NULL with observed lower bounds; whole-mirror original event-ID
independent deduplication remains unverified. These are disclosed limitations,
not values that can be repaired by fabrication. The final report and full audit
state this boundary explicitly.
