# Media (GDELT) monthly handoff — active v1.4

Audit correction: v1.4 fixes Unicode/punctuation normalization and freezes raw
inputs and review rules. Rahul's raw exports arrived December 1; the versioned
`gdelt-v1.4-20261201` build and its raw replay have been verified. That build is
active, and the refreshed join and Steps 15–22 are complete. See
`outputs/handoff/rahul/media_v1_4/README.md` for the corrected SQL and handoff.
The v1.3 details below are history. Their historical SQL/decisions were
produced by the pre-v1.4 code (`624503e`); current normalization code can change
the candidate set and decisions, so use v1.4 and new run names for future builds.

Owner: Rahul (GDELT/media). Step 13. Contract: `outputs/handoff/rahul/README.md`.

**Authoritative table:** `outputs/tables/media/media_monthly.csv` (= run `gdelt-v1.4-20261201`).
264 rows, same IDs and months as `outputs/handoff/rahul/media_monthly_template.csv`.

v1.4 contains 5,714 raw candidate rows, 3,909 technology/normalized-URL records,
and 1,258 counted article matches. Eleven counted matches were recovered versus
v1.3 (nine SF002, two SF017). Their assistant review is retained; the two SF017
matches are borderline and queued for independent team attention. New media
Silver/Gold Parquet is in run `momentum-20261201-v2`. Full raw input snapshots,
checksums, contributor job evidence, export validation and promotion evidence
are preserved. `outputs/handoff/active_pipeline.json` gives the current paths.

The following pipeline/results sections describe v1.3 history unless explicitly
marked v1.4. Current reproduction uses `config/media_v1_4.yml` and fresh run names.

```text
technology_id,month,unique_articles,distinct_sources,coverage_status,
incomplete_source_days,observed_unique_articles,observed_distinct_sources
```

The first four columns are the contract. As in `developer_monthly.csv`, months with
incomplete source coverage have **blank (unknown)** primary metrics and keep observed
lower bounds in `observed_*`. Zero means a complete month with no matching articles.
Incomplete months: **2025-06** (16 days with <50% of median volume) and **2025-07**
(July 1 nearly empty).

## Pipeline

1. **BigQuery** (`config/media_v1_2.yml`, mode `gal_candidates`): GDELT Article List
   (`gdelt-bq.gdeltv2.gal`) rows whose **headline or description** contains an approved
   alias → `signalfusion-515722.gdelt.media_candidates_v1_1` (5,670 rows), plus daily
   volume → `gal_daily_coverage_v1_1`. URLs are never used for matching. SQL: `query.sql`.
2. **Python** (`signalfusion.matching.media`, `signalfusion.transform.media_monthly_v1_1`)
   with rules `config/media_rules_v1.2.yml` (overlay; frozen alias file v1.0.0 unchanged):
   article eligibility → alias + context matching → exclusions → URL canonicalization →
   one record per technology × normalized URL → monthly counts with day-level coverage.

## v1.3 (third Step 13 review, commit 51656ec)

Rules `config/media_rules_v1.3.yml` + reviewed decisions `config/media_review_overrides_v1.3.csv`.

| Review item | Fix |
| --- | --- |
| 1. Physical-security exclusions rejected software articles ("lock", "credentials", "installation", "perimeter") | SF015 exclusions are now physical-security **phrases** (door lock, card reader, video surveillance, building access, construction site, …) and physical-access vendors only. All 28 v1.2 physical rejections were re-reviewed: 7 software articles restored (Descope Agentic Identity Hub, Okta "lock down AI agents", AWS least-privilege, Postman exposure, enterprise IAM, privileged access ×2); the rest stay rejected. Added venue/event terms (matchday, stadium, accreditation) and a healthcare `prior authorization` exclusion found in the full review |
| 2. SF014/SF016 acknowledged false matches | The four flagged records were reviewed: SF014 media-agency planning and Oracle business-planning engine → rejected (also covered by new SF014 exclusions: media/advertising/business planning); SF014 HD Hyundai AI production planning with robots → kept; SF016 crypto-outlet opinion piece → rejected |
| Beyond the review | **Every** counted SF014–SF017 article was reviewed (`full_review_SF014_SF017_counted.csv`): 119 relevant, 10 borderline-relevant, 0 irrelevant after corrections. 19 record-level decisions are recorded with reason, reviewer and evidence in the overrides file; the pipeline fails if an override does not match a candidate. `decision_changes_vs_v1.2.csv` lists all 40 decision changes |

Resulting counts (observed unique articles, 24 months): SF001 19 · SF002 995 · SF003 10 ·
SF004 26 · SF013 47 · **SF014 1** · **SF015 102** · **SF016 0** · **SF017 26** · SF018 21 · SF019 0.
SF001–SF004, SF013 and SF018 decisions are unchanged from v1.2 (their sample precision
is in `precision_sample_v1.2_unchanged_techs.csv`).

## Rules v1.2 (second Step 13 review, commit 88a8cdd) — history

| Review item | Fix |
| --- | --- |
| 1. Unrelated articles (AI holiday planning, bank court "assurance case") | Context terms **replaced** for SF014, SF015, SF016, SF017 with technology-specific terms (e.g. SF014: pddl/planner/robotics/heuristic search; SF017: autonomous/aviation/nuclear/ISO 26262…). Exclusions: SF014 travel/finance/permits, SF017 court/settlement/police/food safety, SF015 physical-security vendors and hardware, SF004 biology. Extra alias context for "evolutionary search", "differential evolution" |
| 2. Non-article pages | `article_eligibility`: code hosts/registries/job boards/tender portals/event sites; URL paths for author profiles, `/company/<id>/` directories, tag/topic/channel pages, forums, jobs, suppliers, sponsored/white papers, packages, publisher book/journal pages, homepages; titles for GitHub repos, job ads, bare "Name, CEO, Company" profiles, archives; market-research releases; corporate filings (10-Q, private placements, debentures); short-title section pages |
| 3. Duplicate Newswise URLs | `publisher_url_rules`, each verified on observed duplicate pairs: newswise.com drops `ad2f`, `aid`; news.ustv.com.tw drops `newsall`, `type`; AZoNetwork sites (azom, azooptics…) and news-medical.net compare parameter names case-insensitively. Other parameters, e.g. webwire `aId`, are kept as article IDs |

Eligibility rejections were audited; three false positives found in the audit (a blog
post with a short title, an interview titled "Name, CEO, Company – …", a news story
mentioning "market") are covered by regression tests.

## Results

| ID | Technology | v1.1 counted | v1.2 counted | v1.1 sample precision | v1.2 sample precision |
| --- | --- | --- | --- | --- | --- |
| SF001 | Cellular automata | 24 | 19 | 14/15 | 13/14 |
| SF002 | Multi-agent systems | 1,026 | 995 | 12/13 | 10/12 |
| SF003 | Constraint programming | 14 | 10 | 12/13 | 9/10 |
| SF004 | Evolutionary algorithms | 41 | 26 | 11/14 | 12/13 |
| SF013 | Quasicrystalline materials | 48 | 47 | 15/15 | 14/14 |
| SF014 | AI planning | 11 | 3 | 0/11 | 1/3 |
| SF015 | Access control systems | 251 | 115 | 8/15 | 13/14 |
| SF016 | Cognitive computing | 20 | 1 | 4/13 | 0/1 |
| SF017 | Safety assurance tooling | 22 | 33 | 6/14 | 11/12 |
| SF018 | Scientific workflow systems | 28 | 21 | 11/14 | 11/12 |
| SF019 | Mathematical information retrieval | 0 | 0 | — | — |

Counts are observed unique articles over 24 months (incl. incomplete months).
Precision = relevant / labelled in a random sample of up to 15 counted articles per
technology, labelled by an assistant review of headlines (unclear items excluded). This
is not independent human validation (Step 23 still required).
`precision_sample_assistant_review.csv` lists every sampled headline and label.

## Run folder `outputs/tables/media/gdelt-v1.2-20261124/`

`media_monthly.csv`, `media_articles.csv` (3,881 records, 1,270 counted, with rejection
reasons), `media_match_audit.csv` (every candidate × technology decision), `media_coverage.csv`,
`precision_sample_assistant_review.csv`, `query.sql`, `run.json` (versions, hashes,
decision counts). v1 and v1.1 run folders are kept as history.

## Limitations for interpretation

- **SF014 (1) and SF016 (0) have almost no qualifying news**; their media score is
  near-zero by construction, not because the pipeline is missing data. SF019 has none.
- SF002 dominates volume (995). Non-English multi-agent articles whose context words are
  not English (e.g. "KI", "IA") are rejected.
- Headline + description only: articles mentioning a technology only deep in the body
  are missed (full-text Web NGrams ≈ 4 TB, beyond the free BigQuery tier).

## Reproduce

```bash
python -m signalfusion.ingest.gdelt --config config/media_v1_3.yml build-sql > query.sql   # run in BigQuery
# export media_candidates_v1_1 and gal_daily_coverage_v1_1 as CSV, then:
python -m signalfusion.transform.media_monthly_v1_1 --config config/media_v1_3.yml \
  --run gdelt-v1.3-20261124 --candidates candidates.csv --daily-coverage daily_coverage.csv
pytest tests/test_media_pipeline.py tests/test_media_v1_1.py tests/test_media_v1_2.py tests/test_media_v1_3.py
```
