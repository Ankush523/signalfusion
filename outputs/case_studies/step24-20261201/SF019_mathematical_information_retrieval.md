# Mathematical information retrieval: Sparse coverage limits the conclusions

**Provisional Step 24 case study.** Step 23 source-quality findings remain open. November 2024–October 2026; dictionary v1.0.0. Read the [shared methods and limits](README.md).

| Measure | July 2026 | October 2026 |
|---|---:|---:|
| Publications | 0 | 1 |
| Observed PushEvents | 3 | 3 |
| Observed article URLs | 0 | 0 |
| R | 0.00 | 16.03 |
| D | 25.33 | 25.33 |
| M | 0.00 | 0.00 |
| TMI | 8.44 | 13.79 |
| Hype Gap | -12.67 | -20.68 |

October 3-Month TMI Change: **+5.34** points. Component contributions: D +0.00, M +0.00, R +5.34.

![Mathematical information retrieval: monthly scores and sensitivity](SF019_case.png)

Mathematical information retrieval has only 13 matched publications, 230 observed PushEvents across four repositories, and zero matched media URLs during the window. In October 2026 its TMI is 13.79, below the ranking threshold of 30. Its positive three-month change of 5.34 points comes entirely from one October publication versus zero in July; observed PushEvents are three in both months. This is a sparse-count movement, not broad evidence of emergence.

The research example concerns mathematical-statement retrieval, and the reviewed MathSearch repository implements equation-query functionality. Its GitHub copy mirrors development from Gerrit, so PushEvents include synchronization activity. They should not be interpreted directly as growth in an organic GitHub developer community.

R→D has an exploratory peak at ten months (r=0.524, 14 pairs). Both media-related correlations are undefined because the observed M series is constant at zero. No media lag can be assigned, and zero must not be replaced with a fabricated association. More importantly, zero matched URLs means no records matched this dictionary and source pipeline; it does not establish that the technology received no attention anywhere.

Both exclusion scenarios leave this case unchanged because there are no counted media matches to remove. Its negative Hype Gap follows mechanically from positive research/developer scores and M=0; it does not demonstrate undervaluation. The useful finding is a coverage limitation: a research-discovered topic may be too narrow or differently named for reliable three-source comparison. The current result warrants examination of aliases and source representativeness before substantive claims, while retaining the frozen baseline for auditability.

Reviewed source examples (captured in Step 23; topic matches, not causal evidence):

- [Research — https://openalex.org/W7155056609](https://openalex.org/W7155056609): Builds a semantic retrieval engine specifically for mathematical statements.
- [Github — 6495461](https://github.com/wikimedia/mediawiki-extensions-MathSearch): Primary repository localization confirms integration of a mathematical search engine and equation-query features; GitHub activity includes Gerrit mirroring.
- Media: no counted article matches; no example is available.

Reproducible numeric evidence: [SF019_monthly_evidence.csv](SF019_monthly_evidence.csv), [lag scenarios](lag_sensitivity.csv), [monthly sensitivity](sensitivity_monthly.csv).
