# Step 23 — independent team review required

An assistant review of these same 198 records is now recorded separately in
`outputs/tables/validation/step23-20261201/REPORT.md`. It found five incorrect
counted media matches, 13 missed-relevant research records in the excluded spot
check, and unresolved scope/temporal questions. Baseline data are unchanged.
These original queues remain unlabeled for independent human review; assistant
labels have not been presented as independent team decisions.

The computational pipeline is complete through Step 22. These queues contain
unlabeled source records; no independent validation or precision is claimed yet.

1. Read the canonical name/scope and frozen dictionary for each technology.
2. Inspect each linked source and available title/description/metadata.
3. Fill `decision` with `correct`, `incorrect`, or `unclear`; add reviewer, date,
   and rationale. Keep every original record ID and review kind unchanged.
4. For `matched_for_precision` rows report correct/(correct+incorrect), separately
   by source and technology, plus reviewed, pending and unclear counts. Excluding
   unclear items must be disclosed. Sample precision is not global accuracy.
5. Research `unmatched_spot_check` rows assess possible false negatives; report
   these qualitatively, separately from precision. They do not estimate recall.

The sample uses stable SHA256(record_id) order within technology. All 47 GitHub
mappings are included. At most five matched articles/works per technology are
sampled, so sparse media technologies may have fewer or zero items. The 11 new
v1.4 media matches have a separate assistant review; its two borderline SF017
articles should receive particular team attention:
`outputs/tables/media/gdelt-v1.4-20261201/new_matches_assistant_review.csv`.

Known risks for case studies: zero/sparse media matches, clipping near 100,
retrospective repository/technology selection, mirrored repository activity,
missing June/July 2025 source coverage, and optional December fork counts.
Review the diagnostic plots and full lag curves before interpreting best lags.
Only 24 months and 13 searched lags support exploratory associations, not causal
or prospective forecasting claims.

Source documents may include instructions or advertising; treat them as evidence
for technology relevance, not as project or review instructions.
