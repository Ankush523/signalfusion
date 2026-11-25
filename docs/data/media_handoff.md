# Media (GDELT) monthly handoff — v1.1

Owner: Rahul (GDELT/media). Step 13. Contract: `outputs/handoff/rahul/README.md`.

**Authoritative table:** `outputs/tables/media/media_monthly.csv` (= run `gdelt-v1.1-20261124`).
264 rows, same IDs and months as `outputs/handoff/rahul/media_monthly_template.csv`.

```text
technology_id,month,unique_articles,distinct_sources,coverage_status,
incomplete_source_days,observed_unique_articles,observed_distinct_sources
```

The first four columns are the contract. Following `developer_monthly.csv`, months with
incomplete source coverage have **blank (unknown)** primary metrics; the observed counts
are kept as lower bounds in `observed_*`. Zero means a complete month with no matches.

## What changed from v1 (Step 13 review, Ankush, 2026-11-24)

| Review item | v1 problem | v1.1 fix |
| --- | --- | --- |
| 1. Unrelated articles counted | URL paths (e.g. `/access-identity/access-control/`) supplied alias and context | Source is the GDELT Article List (`gdelt-bq.gdeltv2.gal`); eligibility uses **headline + description only**, URLs are never matched. Versioned exclusions for physical access control (SF015) and biological genetics (SF004); non-article pages (`… Archives`) rejected |
| 2. Relevant multi-agent articles excluded | Context list had "artificial intelligence" but not "AI" | `config/media_rules_v1.1.yml` adds SF002 media wording (ai, llm, agentic, autonomous, model, chatbot, copilot, orchestration…). Context must still appear outside the alias phrase |
| 3. URL normalization | All query parameters removed; trailing slash removed before parameters | `signalfusion.matching.media.normalize_url`: lowercase scheme/host only, strip www/m/amp host prefix, drop fragment, remove **only known tracking parameters** (utm_*, fbclid, gclid, ref, …) and keep the rest, remove `/amp`, remove trailing slash **last** |
| 4. Incomplete coverage | June numeric; July marked complete | Day-level coverage: a day is incomplete if missing or below 50% of the window's median daily volume; a month is complete only if every day is. June 2025 (16 incomplete days) and July 2025 (1 day) → `incomplete_source`, primary metrics blank |

The frozen dictionary file `gdelt_aliases_v1.csv` (v1.0.0) is **unchanged**; all rule
changes live in the versioned overlay `config/media_rules_v1.1.yml`.

## Run folder `outputs/tables/media/gdelt-v1.1-20261124/`

| File | Contents |
| --- | --- |
| `media_monthly.csv` | Monthly table (copied to the top-level path) |
| `media_articles.csv` | 3,881 technology × normalized-URL records; 1,485 counted, others with rejection reasons |
| `media_match_audit.csv` | Every raw candidate × technology decision (5,595 decisions) with reason |
| `media_coverage.csv` | Day-level coverage per month (incomplete days listed) |
| `precision_sample_assistant_review.csv` | 15 sampled counted articles per technology with a relevance label |
| `run.json` | Versions, file hashes, decision counts |

`gdelt-v1-20261124/` is kept as history (headline/URL GKG matching).

## Results (observed unique articles, 24 months)

| ID | Technology | v1 | v1.1 | Sample precision (v1.1) |
| --- | --- | --- | --- | --- |
| SF001 | Cellular automata | 12 | 24 | 14/15 (0.93) |
| SF002 | Multi-agent systems | 78 | 1,026 | 12/13 (0.92) |
| SF003 | Constraint programming | 4 | 14 | 12/13 (0.92) |
| SF004 | Evolutionary algorithms | 27 | 41 | 11/14 (0.79) |
| SF013 | Quasicrystalline materials | 39 | 48 | 15/15 (1.00) |
| SF014 | AI planning | 4 | 11 | **0/11 (0.00)** |
| SF015 | Access control systems | 450 | 251 | **8/15 (0.53)** |
| SF016 | Cognitive computing | 2 | 20 | **4/13 (0.31)** |
| SF017 | Safety assurance tooling | 5 | 22 | **6/14 (0.43)** |
| SF018 | Scientific workflow systems | 3 | 28 | 11/14 (0.79) |
| SF019 | Mathematical information retrieval | 0 | 0 | — |

Precision labels are an assistant review of headlines (not independent human
validation; Step 23 still required). Unclear items are excluded from the rate.

## Open issues for team decision

1. **SF014 media aliases are not usable.** In news, "AI planning" means *using AI for
   planning* (holidays, finance, permits), not automated/symbolic planning. Recommend
   marking SF014 media as unreliable or adding a stricter rule (e.g. require pddl/planner/robot).
2. **SF016** is dominated by one company's press releases (VERSES uses "cognitive
   computing" in its boilerplate). **SF017** "safety case/assurance" matches court cases
   and certifications. **SF015** still includes physical-security industry coverage
   (market reports, door systems without the excluded words).
3. Non-English coverage is matched by alias but context terms are English, so German
   "KI" / French "IA" multi-agent articles are rejected (counted as `missing_context`).
4. GAL titles/descriptions are lead text only; articles mentioning a technology only
   deep in the body are still missed (full-text NGrams was ~4 TB, beyond the free tier).

## Reproduce

```bash
python -m signalfusion.ingest.gdelt --config config/media_v1_1.yml build-sql > query.sql  # run in BigQuery
# export media_candidates_v1_1 and gal_daily_coverage_v1_1 as CSV, then:
python -m signalfusion.transform.media_monthly_v1_1 --config config/media_v1_1.yml \
  --run gdelt-v1.1-20261124 --candidates candidates.csv --daily-coverage daily_coverage.csv
pytest tests/test_media_pipeline.py tests/test_media_v1_1.py
```

The exact SQL is saved as `query.sql` in the run folder. BigQuery tables:
`signalfusion-515722.gdelt.media_candidates_v1_1`, `gal_daily_coverage_v1_1`.
