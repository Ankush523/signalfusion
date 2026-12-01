# Research monthly handoff — corrected v1.1.1

The canonical table is `outputs/tables/research/research_monthly.csv`: 264 unique
technology-month rows, 11 unchanged strict-Top-50 technologies and November
2024–October 2026. It contains **6,821** publications from **21,853** source candidates.
The versioned run is `outputs/tables/research/remediated-final-20261201/`.

The rule is mapped primary topic plus contextual approved title/abstract phrase,
eligible source publication type and genre/scope adjudication. Sixteen additional
phrases recover all 13 confirmed misses and 1,009 works in total. Forty previously
counted records are excluded/quarantined, including presentations/session material,
a confirmed old work and insufficient scope evidence. All candidates, source IDs,
abstract status, publication type, institutions and review evidence are retained.

`unique_institutions` is a union of known institution IDs across matched works,
not a sum of per-paper counts. Seven truncated authorships retain their prior
resolved evidence. The broader topic monthly table includes all candidates and
must not replace the narrower technology table. Current metadata/classification
remain retrospective, and semantic relevance does not certify scientific truth.

Silver matched/unmatched and Gold research Parquet use `remediated-final-20261201`
under their normal data paths. Complete source CSV/institution totals and CSV vs
Parquet multisets are independently checked. The source storage report records
this evidence. Previous v1.0.0/v1.1.0 tables remain preserved.

[Corrections](../../outputs/tables/remediation/step23-20261201-v1_1/REPORT.md),
[source storage verification](../../outputs/tables/remediation/step23-20261201-v1_1/source_storage_verification.json),
[active pipeline](../../outputs/handoff/active_pipeline.json).
Independent team review is deferred to Ankush. No perfect recall or independent
human precision is claimed.
