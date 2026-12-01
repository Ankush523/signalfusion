# Media monthly handoff — corrected rules v1.6.0

The canonical table is `outputs/tables/media/media_monthly.csv`: 264 unique
technology-month rows in the unchanged project window/cohort. Active versioned
run: `outputs/tables/media/gdelt-v1.6-20261201/`, with **1,187** counted URL matches.
The same 5,714 original v1.4 raw candidates and 730-day coverage inputs are reused;
no new paid BigQuery query is required. Original extraction sidecars/query evidence
remain in the v1.4 Bronze snapshot. GitHub/GDELT aliases are unchanged.

Rules v1.6 enforce headline/description relevance, narrowed safety/workflow scope,
article eligibility and temporal evidence. Aggregator-link pages, demos, events,
vendor reports and generic unsupported mentions are excluded/quarantined.
Seventy-one previously counted URL matches are no longer primary records.
Every original false positive and unclear sampled match is absent from primary
counts; per-record rationale and raw identifiers remain in article/audit tables.

Publisher metadata was audited for 1,220 URLs at the first correction pass. There
are 750 supported dates/months and 470 blocked/unavailable/unsupported outcomes.
Known old articles are excluded, and publication months later than assigned GDELT
months are quarantined. Missing dates are not guessed. Publisher tags/article
JSON-LD outrank unrelated sidebar microdata, and same-month date differences can
retain a month without inventing a day.

Media month is earliest matched **in-window detection**, not publisher month or
first-ever appearance. The corpus includes news/trade/editorial/blog/press
coverage; it is not verified strictly mainstream independent journalism.
URL normalization is deterministic and distinct normalized URLs are counted once
per technology. This is not full semantic syndication deduplication.

June/July 2025 source-incomplete primary counts remain NULL; observed lower bounds
remain in separate columns. Those unknowns propagate into TMI and change values.
Media Silver/Gold Parquet is verified in the current analytical run.

[Corrections and source evidence](../../outputs/tables/remediation/step23-20261201-v1_1/REPORT.md),
[active run pointer](../../outputs/handoff/active_pipeline.json),
[original handoff history](versions/pre-step23-remediation-20261201/media_handoff.md).
Independent team review and presentation checks belong to Ankush.
