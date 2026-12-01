"""Step 24 cases regenerated from corrected inputs, with an honest version comparison."""
import json
import math
from pathlib import Path
import shutil
import yaml
from signalfusion.io import read_csv,write_csv,write_json,sha256
from signalfusion.evaluation.case_studies import score_rows,lag_summary,render_plots
from signalfusion.evaluation.verify_analytics import shifted
from signalfusion.scoring.lead_lag import PAIRS


def build(config_path):
    path=Path(config_path).resolve();root=path.parent.parent;c=yaml.safe_load(path.read_text())
    for k in ['analytics_run','integration_run','media_run','validation_run','output','previous_analytics','previous_integration','repository_map','technology_map','project_config']:c[k]=root/c[k]
    out=c['output'];out.mkdir(parents=True,exist_ok=False)
    project=yaml.safe_load(c['project_config'].read_text());techs=c['technologies']
    if not 3<=len(techs)<=5:raise ValueError('Three to five cases required')
    scenarios={};manifests={}
    for scenario,analysis,integration in [('baseline',c['analytics_run'],c['integration_run']),('previous_version',c['previous_analytics'],c['previous_integration'])]:
        meta=json.loads((analysis/'run.json').read_text());checkpoint=integration/'technology_monthly_features.csv';im=json.loads((integration/'run.json').read_text())
        if sha256(checkpoint)!=im['output_sha256'] or sha256(analysis/'technology_scores.csv')!=meta['artifacts']['technology_scores.csv']:raise ValueError('Case evidence checksum changed')
        bounds=json.loads((analysis/'normalization_bounds.json').read_text())['bounds']
        scenarios[scenario]=score_rows(read_csv(checkpoint),bounds)
        for r in read_csv(analysis/'technology_scores.csv'):
            for metric in ['R','D','M','TMI','TMI_Change_3M','Hype_Gap']:
                actual=None if r[metric]=='' else float(r[metric]);expected=scenarios[scenario][r['technology_id'],r['month']][metric]
                if (actual is None)!=(expected is None) or (actual is not None and not math.isclose(actual,expected,abs_tol=1e-8)):raise ValueError('Case scores differ from saved analysis')
        manifests[scenario]=dict(analysis=str(analysis),score_sha256=sha256(analysis/'technology_scores.csv'),features_sha256=sha256(checkpoint),bounds=bounds)
    repos=read_csv(c['repository_map']);names={r['technology_id']:r['canonical_name'] for r in read_csv(c['technology_map'])}
    facts={};latest=[];lag=[];monthly=[]
    for tech in techs:
        rows=sorted([r for (t,m),r in scenarios['baseline'].items() if t==tech],key=lambda r:r['month']);last=rows[-1];july=scenarios['baseline'][tech,shifted(last['month'],-3)]
        f=dict(canonical_name=names[tech],latest=last,three_month_baseline=july,publication_total=sum(int(r['publication_count']) for r in rows),
               observed_push_events_lower_bound=sum(int(r['observed_push_events']) for r in rows),observed_articles_lower_bound=sum(int(r['observed_unique_articles']) for r in rows),
               repository_count=sum(r['technology_id']==tech for r in repos),three_month_contributions={k:(last[k]-july[k])/3 for k in ['R','D','M']})
        facts[tech]=f;write_csv(out/(tech+'_monthly_evidence.csv'),rows,list(rows[0]))
        for scenario,data in scenarios.items():
            end=data[tech,last['month']];latest.append(dict(scenario=scenario,technology_id=tech,month=last['month'],**{k:end[k] for k in ['publication_count','observed_push_events','observed_unique_articles','R','D','M','TMI','TMI_Change_3M','Hype_Gap']}))
            for pair,leading,following in PAIRS:lag.append(dict(scenario=scenario,technology_id=tech,pair=pair,**lag_summary(data,tech,leading,following)))
            for (t,m),r in sorted(data.items()):
                if t==tech:monthly.append(dict(scenario=scenario,technology_id=t,month=m,**{k:r[k] for k in ['R','D','M','TMI','TMI_Change_3M','Hype_Gap']}))
    write_json(out/'case_facts.json',facts)
    for file,rows in [('comparison_latest.csv',latest),('lag_comparison.csv',lag),('comparison_monthly.csv',monthly)]:write_csv(out/file,rows,list(rows[0]))
    render_plots(scenarios,techs,names,out,comparison=True)
    evidence=read_csv(root/'outputs/case_studies/step24-20261201/cited_evidence.csv')
    # Only cite media examples still supported by current article eligibility.
    counted={(r['technology_id'],r['url_norm']) for r in read_csv(c['media_run']/'media_articles.csv') if r['counted']=='true'}
    evidence=[r for r in evidence if r['source']!='media' or (r['technology_id'],r['record_id']) in counted]
    write_csv(out/'cited_evidence.csv',evidence,list(evidence[0]))
    themes={
      'SF002':'High activity can coexist with a flat or declining clipped index. Read the raw counts as well as TMI: saturation compresses changes near 100. The public repository cohort does not measure all deployment, and the news mix includes press releases.',
      'SF004':'Research and developer activity need not move together. Old-article removal changes the historical media series. The updated lag maxima use corrected data; an exact lag is exploratory, especially with a 12-month boundary and only 24 observations.',
      'SF015':'Interpret the recent change using the R/D/M contributions below. Media and research movement do not establish private enterprise deployment, because the developer cohort contains only selected public repositories. Positive Hype Gap is a relative score balance.',
      'SF018':'Scope/genre corrections remove general AI science, provenance audits, session descriptions and unsupported workflow mentions. A final-month TMI can remain stable while its three-month change moves because the earlier comparator changes.',
      'SF019':'Sparse research and constant-zero matched media limit inference. Undefined media correlations stay undefined. Zero matched news does not establish no attention; MathSearch GitHub activity also includes Gerrit mirroring.'}
    intro='# Corrected Step 24 case studies\n\nDictionary '+project['dictionary_version']+'. All known review findings are applied as exclusions or explicit quarantines. Independent team review remains pending.\n\n'
    for tech in techs:
        f=facts[tech];r=f['latest'];prior=next(x for x in latest if x['technology_id']==tech and x['scenario']=='previous_version')
        doc=f'# {names[tech]}\n\nCorrected baseline; independent team review pending. Period {project["historical_window"]["start_month"][:7]}–{project["historical_window"]["end_month"][:7]}.\n\n'
        doc+=f'![Monthly scores and version comparison]({tech}_case.png)\n\n'+themes[tech]+'\n\n'
        doc+='| Measure | Current corrected | Previous v1.0.0 |\n|---|---:|---:|\n'
        for label,k in [('October publications','publication_count'),('October observed PushEvents','observed_push_events'),('October article URLs','observed_unique_articles'),('R','R'),('D','D'),('M','M'),('TMI','TMI'),('3-Month TMI Change','TMI_Change_3M'),('Hype Gap','Hype_Gap')]:
            fmt=lambda v:f'{v:.2f}' if isinstance(v,float) else str(v)
            doc+=f'| {label} | {fmt(r[k])} | {fmt(prior[k])} |\n'
        doc+=f'\nWhole-window observed totals: {f["publication_total"]:,} matched publications, {f["observed_push_events_lower_bound"]:,} PushEvents in {f["repository_count"]} repositories, and {f["observed_articles_lower_bound"]:,} article URLs. Developer/media totals retain source gaps and are lower bounds under this matching policy.\n\n'
        doc+='July-to-October TMI contributions: '+', '.join(f'{k} {v:+.2f}' for k,v in f['three_month_contributions'].items())+' index points.\n\n'
        doc+='| Signal pair | Current lag | Current r | Pairs | Previous lag |\n|---|---:|---:|---:|---:|\n'
        for pair,_,_ in PAIRS:
            a=next(x for x in lag if (x['scenario'],x['technology_id'],x['pair'])==('baseline',tech,pair));b=next(x for x in lag if (x['scenario'],x['technology_id'],x['pair'])==('previous_version',tech,pair))
            doc+=f'| {pair.replace("_"," ")} | {a["best_lag_months"] if a["best_lag_months"] is not None else "undefined"} | {a["best_correlation"]:.3f}' if a['best_correlation'] is not None else f'| {pair.replace("_"," ")} | undefined | undefined'
            doc+=f' | {a["n_pairs"] or "—"} | {b["best_lag_months"] if b["best_lag_months"] is not None else "undefined"} |\n'
        doc+='\nA negative maximum means no positive association. Lags are descriptive, not causal or significance-tested. Signals already present at the first month cannot establish their original order of appearance.\n\nReviewed source examples:\n\n'
        for e in evidence:
            if e['technology_id']==tech:doc+=f'- [{e["source"]}: {e["record_id"]}]({e["source_url"]}): {e["review_note"]}\n'
        doc+='\n[Monthly evidence]('+tech+'_monthly_evidence.csv), [comparison data](comparison_latest.csv), [lag comparison](lag_comparison.csv).\n\nEach version uses its own frozen global percentile bounds. Differences combine source corrections with recalibration and are not the isolated effect of one exclusion. Research misses corrected by aliases remain limited to the acquired topic pool. Missing developer/media coverage remains NULL. Publisher dates were audited where available; current publisher metadata and GDELT detection timestamps remain distinct.\n'
        filename=tech+'_case.md';(out/filename).write_text(doc);intro+=f'- [{names[tech]}]({filename}): TMI {r["TMI"]:.2f}, change {r["TMI_Change_3M"]:+.2f}.\n'
    intro+='\nAll five cases deliberately contrast trajectories; they are not a representative sample. The comparison is the stored previous version, not a counterfactual held to current bounds. All uncertain records remain in source audit tables, and unknown observations are not zero-imputed. The original Step 23 review and correction-development sample are not post-correction independent accuracy estimates.\n\n[Version protocol](run.json), [latest comparison](comparison_latest.csv), [monthly comparison](comparison_monthly.csv), [lag comparison](lag_comparison.csv), [source examples](cited_evidence.csv).\n'
    (out/'README.md').write_text(intro)
    write_json(out/'run.json',dict(step=24,status='corrected_case_studies',dictionary_version=project['dictionary_version'],source_findings_operationally_addressed=True,independent_team_review_complete=False,
       scenarios=manifests,config_sha256=sha256(path),artifacts={p.name:sha256(p) for p in out.iterdir() if p.is_file()}))
    return out
