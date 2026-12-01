# Access control systems: Recent momentum is primarily media-led

**Provisional Step 24 case study.** Step 23 source-quality findings remain open. November 2024–October 2026; dictionary v1.0.0. Read the [shared methods and limits](README.md).

| Measure | July 2026 | October 2026 |
|---|---:|---:|
| Publications | 40 | 54 |
| Observed PushEvents | 2 | 2 |
| Observed article URLs | 4 | 14 |
| R | 85.87 | 92.66 |
| D | 20.08 | 20.08 |
| M | 43.07 | 72.48 |
| TMI | 49.67 | 61.74 |
| Hype Gap | -9.90 | 16.11 |

October 3-Month TMI Change: **+12.07** points. Component contributions: D +0.00, M +9.80, R +2.26.

![Access control systems: monthly scores and sensitivity](SF015_case.png)

Access control systems is the only technology with positive October three-month TMI change among the six technologies satisfying the project’s TMI≥30 ranking threshold. From July to October 2026, publications rise from 40 to 54 and article matches rise from four to 14, while observed PushEvents remain at two. The media component contributes 9.80 of the 12.07 TMI-point increase; research contributes 2.26 and developer activity zero.

The full-window observed totals are 933 publications, 220 PushEvents across four repositories, and 102 article URLs. The public repository cohort captures a narrow part of access-control activity. It does not measure private identity-management deployments, customer usage, or enterprise purchasing. Flat PushEvents therefore cannot establish flat overall adoption.

R→M peaks contemporaneously (r=0.454, 22 pairs). R→D peaks at 12 months (r=0.707, 12 pairs), exactly the search boundary; D→M peaks at nine months (r=0.552, 14 pairs). These different pairwise maxima do not prove a single chronological chain. Every signal is already positive in the first observation month.

Neither tested exclusion scenario changes the scores or lags. The reviewed identity-platform article supplies a concrete software authorization example, but one relevant article does not validate all coverage or demonstrate demand. October’s positive Hype Gap means media is stronger than the mean research/developer score under the frozen normalization. It does not establish irrational hype. The supported conclusion is a recent increase in measured momentum driven mostly by media attention, with a smaller research contribution.

Reviewed source examples (captured in Step 23; topic matches, not causal evidence):

- [Research — https://openalex.org/W7128959189](https://openalex.org/W7128959189): Models deviations from role-based authorization policies in software environments.
- [Github — 87617508](https://github.com/apache/casbin): Authorization library implementing ACL/RBAC/ABAC policy models.
- [Media — infoworld.com/article/4122386/descope-introduces-agentic-identity-hub-2-0-for-managing-ai-agents.html](https://www.infoworld.com/article/4122386/descope-introduces-agentic-identity-hub-2-0-for-managing-ai-agents.html): Reports an identity platform managing authorization, credentials and access policies for AI agents.

Reproducible numeric evidence: [SF015_monthly_evidence.csv](SF015_monthly_evidence.csv), [lag scenarios](lag_sensitivity.csv), [monthly sensitivity](sensitivity_monthly.csv).
