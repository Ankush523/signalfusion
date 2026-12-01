"""Assemble the final review report and an offline presentation from measured outputs."""
import argparse
from datetime import date
import html
import json
import os
from pathlib import Path
import re
from signalfusion.evaluation.final_charts import load_config
from signalfusion.io import read_csv,write_json,sha256


def table(headers,rows):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(str(x) for x in row)+' |\n' for row in rows)


def inline(text):
    text=html.escape(text)
    text=re.sub(r'!\[([^]]*)\]\(([^)]+)\)',r'<img alt="\1" src="\2">',text)
    text=re.sub(r'\[([^]]*)\]\(([^)]+)\)',r'<a href="\2">\1</a>',text)
    text=re.sub(r'`([^`]+)`',r'<code>\1</code>',text)
    return re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',text)


def markdown_html(md):
    lines=md.splitlines();result=[];i=0
    while i<len(lines):
        line=lines[i]
        if line.startswith('```'):
            code=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
            result.append('<pre>'+html.escape('\n'.join(code))+'</pre>')
        elif line.startswith('| '):
            block=[]
            while i<len(lines) and lines[i].startswith('| '):block.append(lines[i]);i+=1
            headers=[x.strip() for x in block[0].strip('|').split('|')]
            result.append('<table><thead><tr>'+''.join('<th>'+inline(x)+'</th>' for x in headers)+'</tr></thead><tbody>')
            for row in block[2:]:result.append('<tr>'+''.join('<td>'+inline(x.strip())+'</td>' for x in row.strip('|').split('|'))+'</tr>')
            result.append('</tbody></table>');continue
        elif line.startswith('#'):
            level=len(line)-len(line.lstrip('#'));result.append(f'<h{level}>'+inline(line[level:].strip())+f'</h{level}>')
        elif line.startswith('- '):result.append('<p class="list">'+inline(line[2:])+'</p>')
        elif line.strip():result.append('<p>'+inline(line)+'</p>')
        i+=1
    return '\n'.join(result)


def build(config_path):
    if load_config(config_path).get('remediation_run'):
        from signalfusion.evaluation.corrected_report import build as corrected_build
        return corrected_build(config_path)
    c=load_config(config_path);out=c['output'];out.mkdir(parents=True,exist_ok=False)
    analytics=c['analytics_run'];bench=c['benchmark_run'];charts=c['charts'];report=c['report'];report.parent.mkdir(parents=True,exist_ok=True)
    # Keep report copy and figures tied to the same immutable numerical evidence.
    figure_manifest=json.loads((charts/'manifest.json').read_text())
    for source,expected in figure_manifest['input_sha256'].items():
        if sha256(source)!=expected:raise ValueError(f'Figure input changed: {source}')
    for filename,expected in figure_manifest['figures'].items():
        if sha256(charts/filename)!=expected:raise ValueError(f'Figure artifact changed: {filename}')
    benchmark_manifest=json.loads((bench/'run.json').read_text())
    for filename,expected in benchmark_manifest['artifacts'].items():
        if sha256(bench/filename)!=expected:raise ValueError(f'Benchmark artifact changed: {filename}')
    scores=read_csv(analytics/'technology_scores.csv');ranking=read_csv(analytics/'emerging_ranking.csv');lags=read_csv(analytics/'lead_lag_summary.csv')
    bounds=json.loads((analytics/'normalization_bounds.json').read_text());validation=json.loads((c['validation_run']/'summary.json').read_text())
    facts=json.loads((c['case_studies']/'case_facts.json').read_text());summary=read_csv(bench/'summary.csv');storage=read_csv(bench/'storage.csv');environment=json.loads((bench/'run.json').read_text())['environment']
    names={r['technology_id']:r['canonical_name'] for r in scores};latest=sorted([r for r in scores if r['month']==max(x['month'] for x in scores)],key=lambda r:r['technology_id'])
    rel=lambda p:os.path.relpath(p,report.parent)
    chart=lambda name:f'![{name.replace("_"," ")}]({rel(charts/(name+".png"))})\n'
    lookup={(r['scale'],r['layout'],r['query']):r for r in summary};store={(r['scale'],r['layout']):r for r in storage}
    larger=list(dict.fromkeys(r['scale'] for r in summary))[-1]
    csvs=store[larger,'csv'];pq=store[larger,'parquet']
    reduction=100*(1-int(pq['data_bytes'])/int(csvs['data_bytes']))
    speedup=float(lookup[larger,'csv','full_scan']['median_seconds'])/float(lookup[larger,'parquet','full_scan']['median_seconds'])
    md='''# SignalFusion: research-led technology discovery and signal comparison

Final review report, December 1, 2026. Ankush Dutta (ad7822), Madeleine Pelli (mep9253), Rahul Radhakrishna (rr5324).

## Abstract and status

SignalFusion discovers fast-growing OpenAlex topics and compares monthly research output, public developer activity and media attention for a manually narrowed technology cohort. The frozen baseline covers 11 technologies and 24 months, November 2024–October 2026. It contains 264 technology-month rows, of which 242 have complete TMI and 187 have a defined three-month change. Access control systems is the only positive recent mover among six technologies meeting TMI≥30. Multi-agent systems has high measured activity but a slightly negative recent change. These results demonstrate the pipeline and provide exploratory comparisons.

This is a completed review deliverable with **provisional scientific conclusions**. Step 23's assistant review found five incorrect media matches, 13 relevant research exclusions in a spot check, unclear records and temporal anomalies. The active dictionary and score baseline retain those findings for auditability. Independent team validation and source remediation remain open. Steps 25–28 do not convert the baseline into validated causal or predictive evidence.

## 1. Research question and design

Which research-discovered technologies also show developer activity and media attention, and how do their relative momentum and timing differ? The unit of analysis is one technology per complete calendar month. The project compares publications, PushEvents and unique normalized article URLs. It does not measure customers, deployments, commercial value or scientific truth. A negative Hype Gap is not an investment signal.

The pipeline separates Bronze acquisition, Silver source matching, Gold monthly integration, scoring and evaluation. Python and PySpark perform production transforms; Parquet stores analytical layers. SentenceTransformers and ChromaDB propose aliases from representative text, while explicit reviewed rules determine matches. Jupyter remains exploratory. No streaming or orchestration system is required.

## 2. Discovery, cohort and dictionary

Madeleine's eight quarterly primary-topic exports and metadata supply the frozen discovery snapshots. The production transform includes all 4,516 metadata topics, including zero-count groups. It applies Year 1≥50, Year 2≥100, positive annual growth and at least three positive corresponding-quarter count comparisons. Of these topics, 3,406 pass; ranking by annual growth descending, then topic ID for ties, yields the corrected global Top 50. The cohort contains 11 identifiable technologies selected strictly within that Top 50, with all candidate dispositions recorded. These snapshots are reproducible local inputs, not a fresh global API census.

The pinned all-MiniLM-L6-v2 model and persistent Chroma index produced 631 alias proposals from representative source documents. Reviewed dispositions lead to dictionary v1.0.0 with 226 source-scoped rows, including six explicit ambiguous-acronym rejections. Matching preserves source identifiers and logs unmatched/ambiguous records. Qualitative review here means assistant review; independent human approval is not implied.

'''
    md+=table(['Technology ID','Canonical technology'],[(t,names[t]) for t in sorted(names)])
    md+='''
## 3. Source pipelines and missingness

Research matching retains 5,852 publications from 21,853 candidates, with publication dates and institution provenance. Developer processing uses 47 stable-ID repository mappings and records 15,779 observed PushEvents. The public GH Archive mirror lacks original event IDs, so independent event-ID deduplication over the complete mirrored history is unavailable. Preserved original gap-hour data retain IDs and exclude replaced mirror hours. This limitation survives aggregation.

Rahul's corrected GDELT v1.4 exports contain 5,714 candidates and daily coverage evidence. The active pipeline counts 1,258 technology-specific article matches. URL-level uniqueness does not guarantee distinct editorial stories or eliminate syndication. Blogs, press releases, opinion and sponsored content can qualify. Media month reflects earliest matching GDELT detection inside the selected window, not publisher date or first-ever appearance. A publisher-confirmed 2021 tutorial detected in September 2026 demonstrates the temporal distinction.

June 2025 developer coverage lacks two hours; June/July 2025 media coverage is incomplete. Primary counts remain NULL, with observed lower bounds retained separately. December 2025 optional fork counts also remain NULL because three records are unattributable, while PushEvents remain usable. The full technology-month grid is retained. Missing component values produce missing TMI, Hype Gap and any dependent three-month change. They are never replaced with zero.

## 4. Frozen scoring and timing methods

For each primary metric x, compute x_log=log(1+x). Compute score=100×(x_log−P5)/(P95−P5), clipped to [0,100]. The percentile bounds are global per metric across all selected technologies and the full reference period, using exact continuous linear percentiles over non-NULL counts.

'''
    md+=table(['Component','Primary count','P5 log','P95 log','Known rows'],[(k,b['metric'],f"{b['p5_log']:.6f}",f"{b['p95_log']:.6f}",b['reference_non_null_rows']) for k,b in sorted(bounds['bounds'].items())])
    md+='''
R, D and M represent normalized publications, PushEvents and unique article URLs. TMI=(R+D+M)/3. The 3-Month TMI Change is TMI(t)−TMI(t−3 calendar months). Hype Gap=M−(R+D)/2. Equal weights are the frozen project convention, not empirically learned causal weights. Clipping can conceal large raw-count changes near score 100.

The emerging ranking retains latest-month TMI≥30 and sorts by descending three-month change. Negative movers remain eligible. Lead-lag analysis uses signed Pearson correlations for R→D, R→M and D→M at calendar lags 0–12, with at least eight valid pairs and nonconstant series. Positive lag compares the first signal now with the second later. Ties favor the smallest lag. A negative maximum means no positive association; constant series yield no defined peak. Multiple lag searches, small samples, trends, autocorrelation and boundary maxima limit interpretation. There is no significance or causality claim. Full-window cohort selection and calibration make this retrospective analysis, not leakage-free forecasting.

## 5. Results

### Emerging ranking, October 2026

'''
    md+=table(['Rank','Technology','TMI','3M Change','R','D','M','Hype Gap'],[(r['rank'],r['canonical_name'],*[f"{float(r[k]):.2f}" for k in ['TMI','TMI_Change_3M','R','D','M','Hype_Gap']]) for r in ranking])+ '\n'+chart('emerging_ranking')
    md+='''Access control systems increases 12.07 TMI points over July–October 2026. Media contributes 9.80 points, research 2.26 and developer activity zero. Multi-agent systems remains near saturation at TMI 99.01 but decreases 0.99 points; its raw publication increase does not raise an already clipped R score. Five remaining technologies fall below TMI 30 and therefore do not enter the emerging ranking.

### Full-cohort time series and Hype Gap

'''+chart('tmi_overview')+'\n'+chart('hype_gap')+'\n'
    md+=table(['ID','Technology','Technical activity (R+D)/2','M','Hype Gap'],[(r['technology_id'],r['canonical_name'],f"{(float(r['R'])+float(r['D']))/2:.2f}",f"{float(r['M']):.2f}",f"{float(r['Hype_Gap']):.2f}") for r in latest])
    md+='\nThe diagonal in the scatter plot marks equal media and technical scores. Position relative to it describes a normalized balance only. Low M can reflect matching/source limitations. Individual monthly R/D/M/TMI figures for every technology are in the [figure gallery]('+rel(charts/'README.md')+').\n\n### Lead-lag results\n\n'+chart('lead_lag')+'\n'
    md+=table(['ID','Pair','Lag months','Pearson r','Pairs','Interpretation'],[(r['technology_id'],r['pair'].replace('_',' '),r['best_lag_months'] or 'undefined',f"{float(r['best_correlation']):.3f}" if r['best_correlation'] else 'undefined',r['best_n_pairs'] or '—',r['status'].replace('_',' ')) for r in lags])
    md+='''
The selected peaks do not establish one general sequence. For example, scientific workflow systems has no positive R→D relationship even though R→M peaks at three months. Evolutionary algorithms' baseline R→M peak shifts from eight to ten months after excluding one known-old article. Mathematical information retrieval has constant-zero media, making both media-related correlations undefined.

## 6. Matching validation and five case studies

The assistant reviewed 198 queued records. Counted research matches have 52 correct, zero incorrect and three unclear among 55: decided-sample precision is 52/52, while confirmed-correct fraction across all 55 is 94.5%. All 47 repository mappings are supported within the selected cohort. Media has 32 correct, five incorrect and four unclear among 41: decided-sample precision is 32/37=86.5%, while confirmed-correct fraction is 32/41=78.0%. These technology-stratified, unweighted checks do not estimate population accuracy or recall. A separate excluded-research spot check has 13 relevant misses among 55 records, with 14 unclear; it supplies correction leads, not a recall statistic.

'''
    titles={'SF002':'High activity with a clipped plateau','SF004':'Research/developer divergence and a fragile lag','SF015':'Media-led recent momentum','SF018':'A decline that survives confirmed media exclusions','SF019':'Sparse cross-source coverage'}
    files={p.name[:5]:p for p in c['case_studies'].glob('SF*.md')}
    for t,f in facts.items():
        md+=f'- [{f["canonical_name"]}: {titles[t]}]({rel(files[t])}). October TMI {f["latest"]["TMI"]:.2f}, three-month change {f["latest"]["TMI_Change_3M"]:+.2f}.\n'
    md+='''
Case-study sensitivity removes the five confirmed media false positives, then also one publisher-confirmed old tutorial. These counterfactuals preserve NULLs and fixed baseline bounds; hypothetical M-bound refits remain identical. Workflow systems' change becomes −19.42 rather than −21.41 because its July comparator changes, while October TMI remains 37.11. The other three cases are unchanged by these particular exclusions. The research misses and unclear media records remain unresolved. None of these diagnostics modifies the active baseline or substitutes for fresh independent validation.

## 7. Spark / Parquet experiment

'''
    md+=f"The experiment processes one and then three actual GH Archive hours, containing {int(store['one_hour','csv']['rows']):,} and {int(csvs['rows']):,} records. It never replicates rows. Each layout stores the same eight-column projection: event ID/type, repository ID/name, actor ID, timestamp, month and source. The comparison is uncompressed CSV versus Snappy Parquet, unpartitioned and partitioned by month. It is not a full-JSON versus projection size comparison. The three raw gzip inputs total {int(csvs['raw_gzip_bytes'])/1024**2:.2f} MiB.\n\n"
    md+=f"Environment: Spark {environment['spark_version']}, Python {environment['python']}, {environment['machine']}, local[2], four shuffle partitions, adaptive execution disabled. Each layout/query receives one warmup and three measured trials in deterministic shuffled order. Queries aggregate event counts and distinct repositories by month/type, either over all months or selecting November 2024. Dataset reads and query planning occur inside the timed interval; startup/conversion are separate. The OS filesystem cache is not flushed. One-vs-three input hours is a bounded local scaling experiment, not a cluster throughput demonstration.\n\n"
    md+=table(['Scale','Layout','Records','Data MiB','Files','Write seconds'],[(r['scale'],r['layout'],f"{int(r['rows']):,}",f"{int(r['data_bytes'])/1024**2:.2f}",r['data_files'],f"{float(r['write_seconds']):.3f}") for r in storage])+'\n'+chart('benchmark_storage')+'\n'
    md+=table(['Scale','Layout','Query','Median s','Range s','Input MiB','Stages','Shuffle write MiB'],[(r['scale'],r['layout'],r['query'],f"{float(r['median_seconds']):.3f}",f"{float(r['min_seconds']):.3f}–{float(r['max_seconds']):.3f}",f"{float(r['median_input_bytes'])/1024**2:.3f}",r['median_stages'],f"{float(r['median_shuffle_write_bytes'])/1024**2:.3f}") for r in summary])+'\n'+chart('benchmark_runtime')+'\n'
    md+=f"For {int(csvs['rows']):,} records, unpartitioned Parquet reduces data-file storage by {reduction:.1f}% and runs the full-scan query {speedup:.2f}× as fast as CSV in this run. Column pruning and compressed columnar storage reduce measured input bytes. The selective unpartitioned Parquet scan also reads far less than its full scan, consistent with filtering/row-group statistics. The partitioned plan explicitly contains partition filters, but it is slower here than unpartitioned Parquet for both larger queries. Listing/planning overhead and small files can outweigh pruning benefits at this scale. The one-hour case has no partition selectivity and CSV is slightly faster on its full scan. The evidence supports Parquet for storage and larger reads, and supports evaluating partition granularity against actual workloads rather than claiming universal speedups.\n\n"
    md+='''Spark listener task metrics supply input bytes, submitted/executed stage counts, tasks and shuffle bytes for each measured job group. These counters are not physical disk I/O, and metadata read jobs can add stages. Full scans require shuffles for grouping and distinct repositories in every layout. Query-result digests agree across layouts and repetitions, and exceptAll round trips verify the record multiset in every layout. Write timings are single observations after source materialization and should not be interpreted as repeated throughput estimates. Storage sizes exclude sidecars and event logs. Source hashes, query plans, trial order and all 36 trials are preserved; full event logs and generated datasets remain in the local ignored cache. Earlier socket/schema-failed attempts are explicitly incomplete and excluded from the measured run.

## 8. Reproduction and provenance

The current baseline pointer is [active_pipeline.json](../../outputs/handoff/active_pipeline.json). Exact discovery/source reproduction is documented in [Steps 1–12](../steps_1_12.md), integration in [Step 14](../step_14_integration.md), and frozen analytical reproduction in [Steps 15–22](../steps_15_22.md). Local Python/Java dependencies are pinned in requirements.lock. Install the analysis extra for Matplotlib. Original acquisition or model downloads require network access, but this report uses existing local snapshots and makes no new paid queries.

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m signalfusion.evaluation.spark_benchmark --config config/benchmark.yml
.venv/bin/python -m signalfusion.evaluation.final_charts --config config/final_outputs.yml
.venv/bin/python -m signalfusion.evaluation.final_report --config config/final_outputs.yml
```

For a new benchmark, set new output/dataset paths in a copied config under config/ first. For a new chart/report run, set new chart/handoff paths and new report/presentation filenames in a copied final-output config. Generators refuse to overwrite run directories. Browser presentation controls support arrow keys, a slide selector, speaker notes and printing. Its HTML embeds the figures and needs no external assets or network. The Markdown and HTML report use repository-relative figure links and travel with the repository.

## 9. Conclusions and remaining scientific work

The implementation delivers a reproducible multi-source comparison, explicit missingness, frozen formulas and code-generated reporting. The local storage experiment measures practical Parquet benefits while exposing the limits of partitioning at modest scale. The analytical baseline supports exploratory differences in activity, not a causal technology lifecycle or an investment recommendation.

Before definitive interpretation, the team must adjudicate and version corrections for the five media errors, research terminology misses, unclear scope cases and publisher/detection-date discrepancies, rebuild affected source and downstream tables, and conduct independent review. Current source gaps, mirror event-ID limitations, retrospective repository selection, full-window calibration and sparse series must remain in the report even after corrections. Final report/presentation artifacts exist, but the broader scientific definition of done is still conditional on those review gates.

## Evidence index

'''
    for label,p in [('Discovery and shortlist record',Path('docs/steps_1_12.md').resolve()),('Analytical methods and verification',Path('docs/steps_15_22.md').resolve()),('Assistant source review',c['validation_run']/'REPORT.md'),('Case-study methods and source citations',c['case_studies']/'README.md'),('Benchmark trial evidence',bench/'trials.csv'),('Benchmark storage evidence',bench/'storage.csv'),('Benchmark listener metadata and checksums',bench/'run.json'),('Final figure manifest',charts/'manifest.json')]:md+=f'- [{label}]({rel(p)}).\n'
    report.write_text(md)
    css='body{max-width:1100px;margin:48px auto;padding:0 30px;font:17px/1.65 Arial,sans-serif;color:#172b41}h1{font-size:38px;line-height:1.15}h2{margin-top:48px;border-top:1px solid #ccd5dd;padding-top:18px}h3{margin-top:30px}table{border-collapse:collapse;width:100%;font-size:13px;margin:24px 0}th,td{padding:8px;border-bottom:1px solid #dce3e8;text-align:left}th{background:#edf2f5}img{max-width:100%;height:auto}a{color:#126d74}code,pre{background:#edf2f5;font-size:13px}pre{padding:20px;overflow:auto}.list{padding-left:18px} @media print{body{margin:0;max-width:none}h2{break-after:avoid}img,table{break-inside:avoid}}'
    c['report_html'].write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>SignalFusion research report</title><style>'+css+'</style><main>'+markdown_html(md)+'</main></html>')
    build_presentation(c,ranking,facts,validation,summary,storage,speedup,reduction)
    write_json(out/'run.json',dict(steps=[27,28],status='review_deliverables_generated_pending_visual_inspection',
      source_quality_findings_open=True,independent_team_validation_complete=False,
      input_sha256={str(p):sha256(p) for p in [analytics/'technology_scores.csv',analytics/'emerging_ranking.csv',analytics/'lead_lag_summary.csv',analytics/'normalization_bounds.json',bench/'summary.csv',bench/'storage.csv',c['validation_run']/'summary.json',c['case_studies']/'case_facts.json']},
      artifacts={str(p):sha256(p) for p in [report,c['report_html'],c['presentation'],c['presentation'].with_suffix('.json')]}))
    print(report);print(c['presentation'])


def build_presentation(c,ranking,facts,validation,summary,storage,speedup,reduction):
    slides=[]
    def add(title,subtitle='',body='',figure=None,notes='',sources=None,flag=False):
        slides.append(dict(title=title,subtitle=subtitle,body=body,figure=figure,notes=notes,sources=sources or [],flag=flag))
    add('SignalFusion','Research-led technology discovery and signal comparison',
        '<p class="authors">Ankush Dutta<br>Madeleine Pelli<br>Rahul Radhakrishna</p><p class="date">December 1, 2026</p><p class="period">November 2024–October 2026</p>',
        notes='Introduce the question: how do research, public developer activity and media attention compare for technologies selected from growing research topics? Explain that the team is reviewing a frozen baseline with known source findings.',sources=['PROJECT_CONTEXT.md §§1,21,22'])
    add('Activity and recent momentum give different answers','October 2026 baseline, 11 technologies',
        '<div class="split"><div><strong class="big">61.74</strong><h2>Access control TMI</h2><p>Its +12.07 three-month change is the only positive value among six ranking-eligible technologies.</p></div><div><strong class="big">99.01</strong><h2>Multi-agent systems TMI</h2><p>Its three-month change is −0.99 despite a high current score.</p></div></div>',notes='Ask the audience to distinguish a high level from recent acceleration. Both findings use the same frozen global calibration.',sources=['outputs/tables/analytics/momentum-20261201-v2/emerging_ranking.csv'],flag=True)
    add('The question starts with research discovery','Compare monthly signals after narrowing the research candidates',
        '<p class="lead">Which growing research topics also show public developer activity and media attention?</p><div class="split"><div><h2>Unit of analysis</h2><p>One technology per calendar month.<br>11 technologies, 24 months.</p></div><div><h2>Interpretation</h2><p>Exploratory activity comparison.<br>Retrospective cohort and calibration.</p></div></div>',notes='Technology selection uses the full discovery window. Do not present this as a historical real-time investment screen.',sources=['PROJECT_CONTEXT.md §§1–3','config/project.yml'])
    add('Production transforms connect the source layers','Python and PySpark keep acquisition, matching and scoring separate',
        '<div class="flow"><div><h2>Bronze</h2><p>OpenAlex snapshots<br>GH Archive events<br>GDELT raw exports</p></div><div><h2>Silver</h2><p>Canonical technology matches<br>Source IDs and exclusions<br>Coverage evidence</p></div><div><h2>Gold</h2><p>Monthly features in Parquet<br>R / D / M and TMI<br>Rankings and lag summaries</p></div></div><p>SentenceTransformers and Chroma suggest aliases. Reviewed rules determine matches.</p>',notes='Explain where raw provenance is retained and why the Gold table stays at one row per technology-month. Notebooks remain exploratory.',sources=['docs/steps_1_12.md','docs/steps_15_22.md'])
    add('The shortlist stays inside the corrected Top 50','Eight quarterly primary-topic snapshots support reproducible discovery',
        '<div class="split"><div><strong class="big">4,516</strong><h2>Metadata topics</h2><p>3,406 pass the volume and growth filters.<br>The pipeline ranks the global Top 50.</p></div><div><strong class="big">11</strong><h2>Selected technologies</h2><p>All are within the Top 50.<br>Every candidate has a recorded disposition.</p></div></div>',notes='State filters: Year 1 at least 50, Year 2 at least 100, positive annual growth, at least three positive corresponding-quarter comparisons. Frozen contributor snapshots support local reproduction, not a new global refresh.',sources=['docs/steps_1_12.md','outputs/tables/discovery/exact-20261124/top50_review.csv'])
    add('The dictionary fixes cross-source identity','Version 1.0.0 preserves source-specific aliases and context rules',
        '<div class="split"><div><h2>Alias discovery</h2><p>Pinned MiniLM model.<br>Persistent Chroma index.<br>631 proposals with dispositions.</p></div><div><h2>Matching rules</h2><p>226 source-scoped rows.<br>Explicit acronym rejections.<br>Ambiguous and unmatched records stay in audit logs.</p></div></div>',notes='Vector distance proposes terminology but never sets counts or scores. Assistant review is not independent human validation.',sources=['docs/steps_1_12.md','config/dictionary_lock.json'])
    add('Global bounds put the signals on a common scale','Logarithm, exact P5/P95 bounds and clipping are frozen',
        '<div class="formula">x_log = log(1 + x)<br>score = clip(100 × (x_log − P5) / (P95 − P5), 0, 100)</div><div class="split"><div><p>R = publications<br>D = PushEvents<br>M = unique article URLs</p></div><div><p>TMI = (R + D + M) / 3<br>3M Change = TMI(t) − TMI(t−3)<br>Hype Gap = M − (R + D) / 2</p></div></div><p>Bounds are global per metric across the selected cohort and full reference period.</p>',notes='Equal weights are the project convention. A score of 100 can conceal further raw growth. Calibration is retrospective, not leakage-free forecasting.',sources=['outputs/tables/analytics/momentum-20261201-v2/normalization_bounds.json','PROJECT_CONTEXT.md frozen formulas'])
    add('Unknown source coverage remains missing','June 2025 developer and June/July 2025 media gaps affect composite scores',
        '<div class="split"><div><strong class="big">264</strong><h2>Technology-month rows</h2><p>The grid retains every selected month.</p></div><div><strong class="big">242</strong><h2>Known TMI values</h2><p>187 defined three-month changes.<br>Observed lower bounds remain separate.</p></div></div><p>Missing primary counts stay NULL. The pipeline does not impute zeros.</p>',notes='The 77 undefined changes include startup months and dependencies on source gaps. Optional December fork gaps do not invalidate primary PushEvents.',sources=['docs/steps_15_22.md','outputs/tables/analytics/momentum-20261201-v2/technology_scores.csv'])
    add('Only access control has positive eligible momentum','Latest TMI ≥30, sorted by three-month change',figure='emerging_ranking',notes='Negative movers remain eligible under the frozen ranking. The rank is not a list of all positive growth technologies or a ranking by current TMI.',sources=['outputs/tables/analytics/momentum-20261201-v2/emerging_ranking.csv'],flag=True)
    add('The full cohort shows different activity trajectories','Global calibration allows comparison while preserving NULL months',figure='tmi_overview',notes='Gray cells represent missing composite scores. Saturation and different repository coverage limit cross-technology interpretation.',sources=['outputs/tables/analytics/momentum-20261201-v2/technology_scores.csv'],flag=True)
    add('Hype Gap describes a relative score balance','October 2026, all 11 technologies',figure='hype_gap',notes='The diagonal marks equal media and technical activity. Positive Hype Gap does not establish irrational attention, and negative values do not establish undervaluation. Technology ID key is in the report.',sources=['outputs/charts/final/step26-20261201/hype_gap.csv'],flag=True)
    add('Lag maxima vary across technologies and pairs','Signed Pearson correlation, lags 0–12, at least eight complete pairs',figure='lead_lag',notes='Negative maxima mean no positive association. Constant media produces undefined peaks. Search-boundary peaks and multiple comparisons make these descriptive rather than causal.',sources=['outputs/tables/analytics/momentum-20261201-v2/lead_lag_summary.csv'],flag=True)
    case_copy={
      'SF002':('Multi-agent systems stays near the index ceiling','Raw publications rise while developer and media counts fall','July to October: publications 97 to 180, PushEvents 451 to 208, article URLs 74 to 40. R stays clipped at 100. The tested exclusions leave this case unchanged.'),
      'SF004':('One old article changes the evolutionary media lag','The selected research/media peak shifts from eight to ten months','Excluding the publisher-confirmed 2021 tutorial moves the R-to-M peak from eight to ten months. October TMI and its three-month change stay unchanged.'),
      'SF015':('Access control momentum is mainly media-led','Media contributes 9.80 of the 12.07-point TMI increase','July to October publications rise from 40 to 54 and article matches from four to 14. PushEvents stay at two. Four public repositories cannot measure private enterprise deployment.'),
      'SF018':('Workflow systems still decline after exclusions','The July comparator changes even when October TMI stays fixed','Removing two incorrect workflow media matches changes recent TMI movement from −21.41 to −19.42. R-to-M still peaks at three months, but R-to-D has no positive association.'),
      'SF019':('Sparse coverage limits the math retrieval case','Zero matched media makes media-related correlations undefined','Only 13 publications match across the window. One October paper versus zero in July drives the positive 5.34-point change. TMI 13.79 stays below the ranking threshold. MathSearch also includes Gerrit mirror activity.')}
    evidence=read_csv(c['case_studies']/'cited_evidence.csv')
    for tech,(title,subtitle,note) in case_copy.items():
        body='';figure=tech+'_timeseries'
        if tech=='SF004':
            figure=None
            body='<table><thead><tr><th>Measure</th><th>Baseline</th><th>Five exclusions</th><th>Also exclude old article</th></tr></thead><tbody><tr><td>Research/media lag</td><td>8 months</td><td>8 months</td><td>10 months</td></tr><tr><td>Pearson r</td><td>0.548</td><td>0.548</td><td>0.449</td></tr><tr><td>October TMI</td><td>37.21</td><td>37.21</td><td>37.21</td></tr><tr><td>3-Month TMI Change</td><td>−13.08</td><td>−13.08</td><td>−13.08</td></tr></tbody></table><p>The publisher dates the tutorial to 2021. GDELT assigns its detection to September 2026.</p>'
        elif tech=='SF018':
            figure=None
            body='<table><thead><tr><th>Measure</th><th>Baseline</th><th>Five reviewed exclusions</th></tr></thead><tbody><tr><td>July TMI</td><td>58.53</td><td>56.54</td></tr><tr><td>October TMI</td><td>37.11</td><td>37.11</td></tr><tr><td>3-Month TMI Change</td><td>−21.41</td><td>−19.42</td></tr><tr><td>Research/media lag</td><td>3 months</td><td>3 months</td></tr></tbody></table><p>Two confirmed workflow media errors change the earlier comparator. The direction remains negative.</p>'
        add(title,subtitle,body=body,figure=figure,notes=note+' Source examples establish topic relevance, not causality.',sources=[f"outputs/case_studies/step24-20261201/{tech}_monthly_evidence.csv",'outputs/case_studies/step24-20261201/lag_sensitivity.csv','outputs/case_studies/step24-20261201/sensitivity_monthly.csv']+[r['source_url'] for r in evidence if r['technology_id']==tech],flag=True)
    add('Source review found errors that need correction','Assistant checks are technology-stratified and unweighted',
        '<table><thead><tr><th>Counted sample</th><th>Correct</th><th>Incorrect</th><th>Unclear</th><th>Decided precision</th></tr></thead><tbody><tr><td>Research</td><td>52</td><td>0</td><td>3</td><td>52/52</td></tr><tr><td>Repositories</td><td>47</td><td>0</td><td>0</td><td>47/47</td></tr><tr><td>Media</td><td>32</td><td>5</td><td>4</td><td>32/37</td></tr></tbody></table><p>An excluded-research spot check found 13 relevant misses among 55 records. It does not estimate recall.</p>',notes='Confirmed-correct fractions across all sampled counted matches are research 52/55 and media 32/41. Independent team review remains open. The current baseline retains identified errors.',sources=['outputs/tables/validation/step23-20261201/REPORT.md'],flag=True)
    add('The benchmark uses actual source records','One hour vs three hours, with identical projected records in each layout',
        '<div class="split"><div><strong class="big">197,569</strong><h2>One source hour</h2><p>November 2024.</p></div><div><strong class="big">545,401</strong><h2>Three source hours</h2><p>November 2024, April and August 2025.</p></div></div><p>CSV, Snappy Parquet and month-partitioned Parquet.<br>Full aggregation and a selective-month aggregation.<br>One warmup and three shuffled-order measured trials per query/layout.</p>',notes='The benchmark projects eight common fields from original GH Archive JSON without replication. It measures local[2] with four shuffle partitions. Conversion/write times are separate single observations. No cold-cache or cluster-scale claim.',sources=['config/benchmark.yml','outputs/tables/benchmark/step25-20261201/run.json'])
    add('Parquet is faster for the larger scan in this run','Month partitioning adds overhead at this modest scale',figure='benchmark_runtime',notes=f'The larger full-scan Parquet speedup over CSV is {speedup:.2f} times. Inspect ranges in summary.csv. Partitioned Parquet is slower than unpartitioned for both larger queries. One-hour CSV is slightly faster. Spark input-byte counters are not physical disk I/O.',sources=['outputs/tables/benchmark/step25-20261201/summary.csv'])
    add('Parquet reduces projected storage by about 72%','Larger dataset, identical eight-column projection',figure='benchmark_storage',notes=f'Exact storage reduction is {reduction:.1f} percent for unpartitioned Parquet versus uncompressed CSV. All six record-multiset round trips and query-result checks pass. This comparison does not compare full raw JSON with a smaller projection.',sources=['outputs/tables/benchmark/step25-20261201/storage.csv'])
    add('The deliverables support a reproducible review','Scientific conclusions remain provisional until source corrections close',
        '<div class="split"><div><h2>Delivered</h2><p>Frozen scores and ranked outputs.<br>Five evidence-backed case studies.<br>Measured Spark benchmark.<br>Final figures and report.</p></div><div><h2>Next review</h2><p>Adjudicate matching and timing findings.<br>Version source corrections and rebuild.<br>Complete independent team validation.<br>Retain coverage and cohort limitations.</p></div></div>',notes='The engineering artifacts are complete for review. Do not say the scientific definition of done has passed. The team should check all steps together next, as requested.',sources=['PROJECT_CONTEXT.md §23','outputs/tables/validation/step23-20261201/REPORT.md'])
    add('All figures trace back to saved evidence','The repository carries code, configuration, tables and source checksums',
        '<p class="lead">Reproduce the benchmark, regenerate figures, then assemble the report and presentation.</p><div class="commands">python -m signalfusion.evaluation.spark_benchmark<br>python -m signalfusion.evaluation.final_charts<br>python -m signalfusion.evaluation.final_report</div><p>Use the pinned environment and new run paths. Read the report for exact commands and the full evidence index.</p>',notes='The report links to acquisition, integration and analytical reproduction instructions. Speaker notes and source citations remain embedded in this offline deck. Arrow keys navigate, N toggles notes and P opens printing.',sources=['docs/report/signalfusion_report.md','README.md'])
    # Embed SVG evidence so the presentation is one offline file; no rasterized slide screenshots.
    sections=[]
    for i,s in enumerate(slides):
        art=''
        if s['figure']:
            svg=(c['charts']/(s['figure']+'.svg')).read_text();svg=svg[svg.index('<svg'):]
            # Matplotlib repeats generated IDs; namespace them to keep clip paths independent.
            ids=re.findall(r'\bid="([^"]+)"',svg)
            for old in sorted(set(ids),key=len,reverse=True):
                svg=svg.replace(f'id="{old}"',f'id="s{i}_{old}"').replace(f'#{old}"',f'#s{i}_{old}"').replace(f'#{old})',f'#s{i}_{old})')
            art='<div class="figure">'+svg+'</div>'
        note='<h3>Presenter cue</h3><p>'+html.escape(s['notes'])+'</p><h3>Sources</h3><ul>'+''.join('<li>'+html.escape(x)+'</li>' for x in s['sources'])+'</ul>'
        bracket='<div class="review">[Source corrections and independent validation remain open. Frozen baseline shown.]</div>' if s['flag'] else ''
        sections.append(f'<section class="slide {"cover" if i==0 else ""}" data-slide="{i}" aria-label="Slide {i+1}: {html.escape(s["title"],quote=True)}"><h1>{html.escape(s["title"])}</h1><p class="subtitle">{html.escape(s["subtitle"])}</p><div class="content">{s["body"]}{art}</div>{bracket}<footer>SignalFusion research review<span>{i+1:02} / {len(slides):02}</span></footer><aside class="notes">{note}</aside></section>')
    style='''*{box-sizing:border-box}body{margin:0;background:#dfe6eb;font-family:Arial,sans-serif;color:#172b41;overflow:hidden}.stage{position:absolute;width:1280px;height:720px;left:50%;top:50%;transform:translate(-50%,-50%) scale(var(--scale,1));transform-origin:center;background:#fff;box-shadow:0 12px 60px #172b4130}.slide{position:absolute;inset:0;padding:42px 52px 35px;display:none;background:#fff}.slide.active{display:block}h1{font-size:36px;font-weight:600;line-height:1.13;margin:0 0 12px;letter-spacing:-.8px}.subtitle{font-size:21px;line-height:1.25;color:#536777;margin:0 0 24px}.content{height:500px;font-size:25px;line-height:1.45}.content p{margin:12px 0 22px}.content h2{font-size:26px;margin:10px 0 20px}.split{display:grid;grid-template-columns:1fr 1fr;gap:60px;padding-top:25px}.split>div{border-top:3px solid #167963;padding-top:14px}.big{font-size:76px;line-height:1.1;letter-spacing:-2px;color:#167963}.lead{font-size:34px;max-width:1000px;line-height:1.3}.flow{display:grid;grid-template-columns:1fr 1fr 1fr;gap:35px;margin:40px 0}.flow>div{border-top:4px solid #167963}.formula{font-size:29px;line-height:1.7;background:#edf3f5;padding:20px 28px}.formula+.split{padding-top:10px}.formula~p{font-size:20px}.figure{width:100%;height:490px;display:flex;align-items:center;justify-content:center}.figure svg{max-width:100%;max-height:100%;width:100%;height:100%}footer{position:absolute;bottom:22px;left:52px;right:52px;color:#667786;font-size:14px;display:flex;justify-content:space-between}.review{position:absolute;bottom:47px;left:52px;color:#a7453c;font-size:14px}.cover{background:#172b41;color:#fff;padding-top:100px}.cover h1{font-size:74px;font-weight:500;letter-spacing:-2px}.cover .subtitle{font-size:30px;max-width:890px;color:#d5e3e8;margin-top:24px}.cover .authors{font-size:23px;line-height:1.5;margin-top:70px}.cover .date{font-style:italic;font-size:20px;color:#d5e3e8}.cover .period{position:absolute;right:52px;bottom:88px;font-size:20px;color:#9fd4c5}.cover footer{color:#b9cad5}.cover footer span{display:none}table{width:100%;border-collapse:collapse;margin:40px 0;font-size:24px}th,td{text-align:left;border-bottom:1px solid #cbd6de;padding:20px 12px}th{color:#167963;font-size:21px}.commands{font:23px/1.8 monospace;padding:24px;background:#edf3f5}.notes{display:none;position:absolute;inset:180px 60px 70px;background:#f8fafb;border:2px solid #167963;padding:25px;overflow:auto;z-index:10;font-size:19px;line-height:1.5;box-shadow:0 0 0 500px #172b4150}.notes li{font-size:15px;overflow-wrap:anywhere}.notes h3{margin:0 0 10px}body.show-notes .active .notes{display:block}nav{position:fixed;bottom:4px;left:50%;transform:translateX(-50%);display:flex;gap:8px;z-index:20;padding:5px 10px;background:#172b41;border-radius:6px}button,select{font:13px Arial;padding:5px 9px;background:#fff;color:#172b41;border:0;border-radius:3px}select{width:250px}button:focus-visible,select:focus-visible{outline:3px solid #44b999}@media print{@page{size:16in 9in;margin:0}body{overflow:visible;background:white}.stage{position:static;transform:none;width:auto;height:auto;box-shadow:none}.slide,.slide.active{display:block;position:relative;width:1280px;height:720px;break-after:page;page-break-after:always}.slide:last-child{break-after:auto}.notes,body.show-notes .notes,nav{display:none!important}}'''
    script='''const slides=[...document.querySelectorAll('.slide')];const picker=document.querySelector('select');let index=0;function fit(){document.documentElement.style.setProperty('--scale',Math.min(innerWidth/1280,(innerHeight-42)/720))}function show(n){index=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,i)=>{s.classList.toggle('active',i===index);s.setAttribute('aria-hidden',i!==index)});picker.value=index;location.hash='slide-'+(index+1)}picker.onchange=()=>show(Number(picker.value));document.querySelector('#prev').onclick=()=>show(index-1);document.querySelector('#next').onclick=()=>show(index+1);document.querySelector('#notes').onclick=()=>document.body.classList.toggle('show-notes');document.querySelector('#print').onclick=()=>window.print();window.addEventListener('keydown',e=>{if(e.target.tagName==='SELECT')return;if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();show(index+1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();show(index-1)}if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1);if(e.key.toLowerCase()==='n')document.body.classList.toggle('show-notes');if(e.key.toLowerCase()==='p')window.print()});window.onresize=fit;fit();show(Number((location.hash.match(/slide-(\\d+)/)||[])[1]||1)-1);'''
    options=''.join(f'<option value="{i}">{i+1}. {html.escape(s["title"])}</option>' for i,s in enumerate(slides))
    doc='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SignalFusion presentation</title><style>'+style+'</style><main class="stage">'+''.join(sections)+'</main><nav aria-label="Presentation controls"><button id="prev" aria-label="Previous slide">←</button><select aria-label="Choose slide">'+options+'</select><button id="next" aria-label="Next slide">→</button><button id="notes">Notes (N)</button><button id="print">Print (P)</button></nav><script>'+script+'</script></html>'
    c['presentation'].parent.mkdir(parents=True,exist_ok=True);c['presentation'].write_text(doc);write_json(c['presentation'].with_suffix('.json'),dict(title='SignalFusion',status='provisional_review_deck',slides=slides,format='self-contained HTML with inline SVG evidence and speaker notes',pptx_export=False))


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='config/final_outputs.yml');a=p.parse_args();build(a.config)
if __name__=='__main__':main()
