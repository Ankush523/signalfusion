# Multi-agent systems: High activity with a plateau in the clipped index

**Provisional Step 24 case study.** Step 23 source-quality findings remain open. November 2024–October 2026; dictionary v1.0.0. Read the [shared methods and limits](README.md).

| Measure | July 2026 | October 2026 |
|---|---:|---:|
| Publications | 97 | 180 |
| Observed PushEvents | 451 | 208 |
| Observed article URLs | 74 | 40 |
| R | 100.00 | 100.00 |
| D | 100.00 | 97.63 |
| M | 100.00 | 99.39 |
| TMI | 100.00 | 99.01 |
| Hype Gap | 0.00 | 0.57 |

October 3-Month TMI Change: **-0.99** points. Component contributions: D -0.79, M -0.20, R +0.00.

![Multi-agent systems: monthly scores and sensitivity](SF002_case.png)

Multi-agent systems has the highest October TMI among these cases, but its three-month change is slightly negative. Between July and October 2026, publications rise from 97 to 180 while observed PushEvents fall from 451 to 208 and article matches fall from 74 to 40. R is already clipped at 100 in both months; D and M remain close to their upper bounds. A near-100 TMI therefore compresses substantial changes in raw activity. It does not demonstrate fresh acceleration.

Over the full window, the pipeline matches 1,660 publications, 8,724 observed PushEvents across five repositories, and 1,004 observed article URLs. All three signals are already positive in November 2024. Their earlier emergence cannot be ordered from this window.

The strongest R→M association is contemporaneous (r=0.681, 22 pairs). R→D peaks at nine months (r=0.428, 15 pairs). The maximum signed D→M correlation is negative even at its selected lag: this provides no positive developer-to-media relationship. The series are highly saturated and the lag search is exploratory.

Neither media-exclusion scenario changes this case. That only establishes insensitivity to the six specifically reviewed records; it does not resolve the research misses or independently validate the full source population. The cited press release supports topic relevance, not independent evidence of enterprise adoption. The defensible reading is sustained high measured activity with a recent plateau in the normalized index.

Reviewed source examples (captured in Step 23; topic matches, not causal evidence):

- [Research — https://openalex.org/W7166539655](https://openalex.org/W7166539655): Builds executable multi-agent communication workflows and evolves their topology.
- [Github — 680120071](https://github.com/microsoft/autogen): Current primary README explicitly confirms a framework for multi-agent AI applications; archival status does not invalidate historical relevance.
- [Media — floydct.com/online_features/press_releases/cognizant-leads-enterprises-into-next-generation-of-ai-adoption-with-neuro-ai-multi-agent-accelerator/article_d5872a87-780b-5461-a426-611cfe5c5a04.html](https://www.floydct.com/online_features/press_releases/cognizant-leads-enterprises-into-next-generation-of-ai-adoption-with-neuro-ai-multi-agent-accelerator/article_d5872a87-780b-5461-a426-611cfe5c5a04.html): Reports a multi-agent development framework and service suite.

Reproducible numeric evidence: [SF002_monthly_evidence.csv](SF002_monthly_evidence.csv), [lag scenarios](lag_sensitivity.csv), [monthly sensitivity](sensitivity_monthly.csv).
