# Scientific workflow systems: A recent decline survives correction of two media errors

**Provisional Step 24 case study.** Step 23 source-quality findings remain open. November 2024–October 2026; dictionary v1.0.0. Read the [shared methods and limits](README.md).

| Measure | July 2026 | October 2026 |
|---|---:|---:|
| Publications | 24 | 19 |
| Observed PushEvents | 23 | 1 |
| Observed article URLs | 4 | 2 |
| R | 74.43 | 69.27 |
| D | 58.08 | 12.67 |
| M | 43.07 | 29.40 |
| TMI | 58.53 | 37.11 |
| Hype Gap | -23.18 | -11.57 |

October 3-Month TMI Change: **-21.41** points. Component contributions: D -15.14, M -4.56, R -1.72.

![Scientific workflow systems: monthly scores and sensitivity](SF018_case.png)

Scientific workflow systems combines a rising research trajectory over the full window with sharply weaker developer activity near its end. Between July and October 2026, publications fall from 24 to 19, observed PushEvents from 23 to one, and media matches from four to two. All three components contribute to the recent TMI fall; developer activity accounts for about 15.14 of the 21.41 lost points.

Across the window, the observed totals are 261 publications, 1,719 PushEvents in four repositories, and 21 article URLs. The selected research and workflow-engine examples establish topical relevance. They do not show that increased publications caused new workflow adoption.

Baseline R→M has its strongest association at three months (r=0.719, 19 pairs). R→D has no positive correlation at any eligible lag: even its maximum is negative. D→M is very weak (r=0.066, 12 pairs at 11 months). A general research→developer→media sequence is therefore unsupported.

Step 23 found two incorrect media matches for this technology: a clinical-dataset provenance article and a generic AI-assisted physics article. Removing the five confirmed false positives globally removes those two here. October TMI stays 37.11, but the July comparator falls, making the three-month change −19.42 rather than −21.41. The direction remains negative. R→M still peaks at three months (r=0.736); D→M falls to approximately zero (r=0.003). Excluding the separate known-old evolutionary-algorithm article adds no change here.

This case shows why correction can change a growth measure even when its final-month score is unchanged. The surviving R→M association remains provisional: an unclear workflow media record and research matching gaps are unresolved, and publisher dates have not been comprehensively audited.

Reviewed source examples (captured in Step 23; topic matches, not causal evidence):

- [Research — https://openalex.org/W7202024966](https://openalex.org/W7202024966): Provides an R implementation of the Galaxy API for computational workflow execution and management.
- [Github — 34136406](https://github.com/broadinstitute/cromwell): Scientific workflow execution engine supporting scalable research computation.
- [Media — campustechnology.com/articles/2026/07/01/anthropic-nvidia-move-ai-agents-deeper-into-scientific-workflows.aspx](https://campustechnology.com/articles/2026/07/01/anthropic-nvidia-move-ai-agents-deeper-into-scientific-workflows.aspx): Reports an AI scientific workbench integrating research tools, auditable artifacts and specialized workflows.

Reproducible numeric evidence: [SF018_monthly_evidence.csv](SF018_monthly_evidence.csv), [lag scenarios](lag_sensitivity.csv), [monthly sensitivity](sensitivity_monthly.csv).
