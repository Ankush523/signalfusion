# Step 23 — assistant source and analytical validation

**Outcome: review completed with findings; source quality is not fully cleared.**
This is a transparent assistant review, not independent human/team validation.
The 198 original queued records were reviewed without replacing or dropping any
sample. The original team queues remain blank for independent review.
Active source counts, dictionary, bounds, scores and ranking are unchanged.

## Method and evidence

Relevance was assessed against the frozen canonical technology scopes, using
saved OpenAlex titles/abstracts, original repository descriptions/topics, and
GDELT titles/descriptions. Selected ambiguous records were checked against primary
pages/files. Every label has a rationale, reviewer type and timestamp. Evidence
indexes retain IDs, source file hashes and metadata dates. Missing abstracts,
bot-blocked pages and unresolved scope are disclosed rather than guessed.

The labels assess technology relevance and article eligibility. They do not
certify scientific truth, peer-review status, publication dates, repository
historical discoverability, or the completeness of the source universe.
Research methods/structured frameworks may support a technology without shipping
software; generic discussion without an identifiable method/system is insufficient.
Blogs, press releases, opinion and sponsored interviews are identified as source
types; relevance is separate from whether coverage is strictly mainstream news.

## Matching results

| Source | Sampled counted matches | Correct | Incorrect | Unclear | Precision among decided labels | Confirmed correct / all sampled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Research | 55 | 52 | 0 | 3 | 52/52 = 100% | 52/55 = 94.5% |
| GitHub mapped repositories | 47 | 47 | 0 | 0 | 47/47 = 100% | 47/47 = 100% |
| Media | 41 | 32 | 5 | 4 | 32/37 = 86.5% | 32/41 = 78.0% |

Precision = correct/(correct+incorrect). Unclear records are excluded from that
one denominator **and explicitly retained in the adjacent columns**. Confirmed
correct/all sampled is a label fraction, not a statistical confidence bound.
These are unweighted technology-stratified sample results, not estimates of
whole-corpus accuracy. GitHub covers the entire selected 47-repository cohort,
not all relevant GitHub repositories. Prior assistant curation creates reviewer
non-independence. A 1/1 media result for AI planning is weak evidence, not robust
coverage validation. SF016/SF019 have no counted media matches to sample, so their
precision is undefined rather than 100%.

Per-technology tables: `research_precision.csv`, `github_precision.csv`, and
`media_precision.csv`. Record-level labels: the three `*_review.csv` files.

## What the source review found

### Five definite media false positives

Exact correction targets are in `proposed_media_exclusions.csv`:

- SF001: an interactive [cellular-automata playground](https://paraschopra.github.io/1d-ca/) was counted as an article.
- SF003: a [book-promotion scenario](https://www.naturalnews.com/2026-05-30-the-void-age-bootstrap-protocol-by-daniel-lee.html) uses constraint satisfaction as a generic objective, without an identifiable constraint-programming solver/method.
- SF017: a [paid aviation workshop/event listing](https://www.halldale.com/aviation_digital_safety_assurance) was counted as a news article.
- SF018: a [clinical-dataset provenance audit](https://www.news-medical.net/news/20260714/Unreliable-datasets-are-shaping-clinical-prediction-models.aspx) concerns data quality rather than workflow/provenance software.
- SF018: a [general-purpose LLM-assisted physics story](https://economictimes.indiatimes.com/tech/artificial-intelligence/after-vibe-coding-what-is-vibe-physics-anthropics-claude-can-research-like-a-grad-student/articleshow/129780914.cms) does not establish a scientific workflow-management/provenance system.

The proposals are review artifacts, not applied processing overrides. Do not train
on this sample and then describe its post-correction precision as an independent
holdout result. Any rule update needs a versioned rebuild and fresh evaluation.

### Thirteen semantically relevant research exclusions

The separate 55-record unmatched spot check found 28 supported exclusions,
13 missed-relevant records and 14 unresolved records. This does **not** estimate
recall: the check is confined to the mapped topic candidate pools and sampled
excluded records, not all relevant OpenAlex works.

`research_missed_relevant.csv` includes Life-like CA terminology, Portuguese
multi-agent research, Spanish evolutionary algorithms, SAT/pseudo-Boolean solver
methods, LLM task planning, authorization enforcement and cognitive-workspace
architectures. Most are terminology/language gaps, not arithmetic failures.
Any alias expansion must be disambiguated, reviewed and versioned; the frozen
v1.0.0 dictionary has not been edited. Broad labels such as SAT, agents, planning,
provenance or safety are unsafe synonyms without context.

### Scope uncertainty

Three matched research records are unresolved: two concern abstract quasicrystal
mathematics without an established engineered-materials link, and one lacks an
abstract sufficient to establish an operational cognitive architecture.

Four sampled media records remain unresolved: three concern engineering
assurance services/certification/procurement rather than identifiable safety-case
tooling; one drug-discovery provenance page was bot-blocked and its snippet was
insufficient to establish workflow software. Both new SF017 assurance-service
records receive supplementary `unclear` judgments in `priority_scope_review.csv`;
one overlaps the main media sample, so they are not added to its denominator.

Some apparent headline false positives were **not** upheld after reading more:
[the visual-programming essay](https://interjectedfuture.com/visual-programming-is-stuck-on-the-form/)
substantively discusses CellPond's cellular-automaton language/virtual machine.
The label reflects this additional evidence rather than copying earlier
headline-only preliminary judgments.

### Timing and genre matter for the research question

`temporal_and_metadata_flags.csv` records three examples:

1. The [genetic-algorithm parking tutorial](https://trekhleb.dev/blog/2021/self-parking-car-evolution/)
   is publisher-dated September 28, 2021, but is assigned to September 2026 by
   the earliest in-window GDELT observation. Its content is relevant; its timing
   cannot be treated as evidence of a newly published 2026 article.
2. OpenAlex W7137671096 references AUTOMATA 2016 in its title but has a saved
   publication date of August 28, 2025. The original publication/version date
   needs reconciliation; the title alone does not establish the correct date.
3. OpenAlex W7204886584 is typed article although its abstract describes a talk/
   presentation. The genre needs review separately from technological relevance.

Media month currently means earliest matched GDELT detection **within this
analysis window**, not independently verified publisher publication month or
first-ever GDELT discovery. Re-crawled old material can therefore affect the series.
An audit of all 1,258 counted matches found no cases where a later counted-match
month was assigned to an earlier rejected-match month. That check does not
resolve the publisher-date problem. Never invent missing publication dates.

M also includes technical blogs, opinion, press releases and sponsored interviews;
it is not a verified mainstream-news-only series. Report the operational source
scope explicitly or evaluate a separately versioned publisher/article-type filter
before making strictly mainstream-media claims.

## Analytical validation: five technologies

`analytical_validation.png` plots monthly R, D, M and TMI beside Hype Gap for
five deliberately contrasting technologies. It was visually inspected. These are
baseline diagnostics, not post-remediation results or final Step 24 case studies.
Unknown source months remain line breaks/gray bands. Full-window selection and
normalization remain retrospective; clipping and only 24 observations restrict
interpretation. A correlation peak is not proof of early prediction or causality.

| Technology | October 2026 TMI | 3M change | Hype Gap | Validation interpretation |
| --- | ---: | ---: | ---: | --- |
| Multi-agent systems | 99.01 | −0.99 | +0.57 | All signals are already present at the window start; high scores saturate late. Strongest R→M association is contemporaneous (r=.681, 22 pairs), not evidence that research appeared first. |
| Evolutionary algorithms | 37.21 | −13.08 | −55.81 | Research generally rises while developer/media activity is weaker. R→D peak is at the searched boundary of 12 months (r=.616, 12 pairs); old-article timing needs review before interpreting media lag. |
| Access control systems | 61.74 | +12.07 | +16.11 | October media rises while developer activity in the selected cohort is lower. This is the only positive current change among ranking-eligible technologies. Positive Hype Gap means score imbalance, not proof of irrational hype; R→D's 12-month boundary peak is exploratory. |
| Scientific workflow systems | 37.11 | −21.41 | −11.57 | Research rises while developer activity declines. R→D remains negative across searched lags. R→M peaks at 3 months (r=.719, 19 pairs), but media scope errors make that interpretation provisional. |
| Mathematical information retrieval | 13.79 | +5.34 | −20.68 | Below the TMI 30 eligibility cutoff despite positive change. Constant-zero matched media produces undefined media correlations. Negative Hype Gap does not prove under-recognition because matching coverage is unvalidated. |

The series do not establish first appearance before November 2024; any signal
already present at the left boundary is left-censored. Current repository labels,
contributor snapshots, missing archive periods and sampling limitations remain.

## Required follow-up before definitive case-study/report conclusions

1. Version and apply the five confirmed media exclusions; inspect similar page
   types/incidental mentions elsewhere. Rebuild affected monthly/scoring outputs.
2. Resolve the SF017/SF018 scope ambiguities and the research materials/architecture
   boundaries with the team; preserve unresolved labels instead of guessing.
3. Review the 13 research false negatives and propose contextual/multilingual
   terminology updates under a **new dictionary version**, followed by a rebuild
   and a fresh sample. No frozen input is silently changed.
4. Reconcile timing/genre anomalies and explicitly document GDELT detection month
   versus publisher date and the breadth of the media-source mix.
5. Retain independent team review as outstanding. Computational checks passing
   does not substitute for source-quality or temporal-validity checks.

## Reproduction

Qualitative labels are recorded review data, not inferred by code. Recalculate
precision from the saved files with `matching_quality.summarize`; its tests check
unclear/empty denominators, separate unmatched checks and sample completeness.
Render the configured five-tech plots with:

```bash
.venv/bin/python -m signalfusion.evaluation.analytical_validation --config config/validation.yml
.venv/bin/python -m pytest -q tests/test_matching_quality.py
```

See `review_manifest.json`, `research_evidence_index.csv`, `github_evidence_index.csv`,
`primary_source_checks.json`, `analytical_evidence.json` and `temporal_checks.json`.

The full regression suite passed: 104 tests, including three new checks for the
review denominators and sample integrity. Dictionary, active-source and analytical
artifact checksums still match the baseline. Passing computational tests does not
override the source-quality findings above.
