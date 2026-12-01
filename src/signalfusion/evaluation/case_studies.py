"""Step 24 evidence/plots and explicitly counterfactual media-exclusion sensitivity."""
import argparse
from datetime import date
import json
import math
import os
from pathlib import Path
import statistics

import yaml

from signalfusion.evaluation.verify_analytics import shifted, quantile
from signalfusion.io import read_csv, write_csv, write_json, sha256
from signalfusion.scoring.normalize import METRICS
from signalfusion.scoring.lead_lag import PAIRS
from signalfusion.transform.media_monthly_v1_1 import build_monthly


def exclude_reviewed(articles, exclusions):
    keys=[(r['technology_id'],r['url_norm']) for r in exclusions]
    if len(keys)!=len(set(keys)):raise ValueError('Duplicate proposed exclusion')
    counted={(r['technology_id'],r['url_norm']) for r in articles if r['counted']=='true'}
    if not set(keys)<=counted:raise ValueError('Exclusion does not match a counted baseline article')
    return [dict(r,counted='false') if (r['technology_id'],r['url_norm']) in set(keys) else dict(r) for r in articles]


def score_rows(features,bounds):
    result={}
    for source in features:
        row=dict(source)
        for component,metric in METRICS.items():
            count=source[metric]
            b=bounds[component]
            row[component]=None if count in ('',None) else max(0.,min(100.,100*(math.log1p(int(count))-b['p5_log'])/(b['p95_log']-b['p5_log'])))
        complete=all(row[c] is not None for c in METRICS)
        row['TMI']=(row['R']+row['D']+row['M'])/3 if complete else None
        row['Hype_Gap']=row['M']-(row['R']+row['D'])/2 if complete else None
        result[row['technology_id'],row['month']]=row
    for (tech,month),row in result.items():
        previous=result.get((tech,shifted(month,-3)),{}).get('TMI')
        row['TMI_Change_3M']=row['TMI']-previous if row['TMI'] is not None and previous is not None else None
    return result


def lag_summary(rows,tech,leading,following,maximum_lag=12,minimum_pairs=8):
    valid=[]
    for lag in range(maximum_lag+1):
        pairs=[]
        for (t,month),r in rows.items():
            if t!=tech:continue
            y=rows.get((t,shifted(month,lag)),{}).get(following)
            if r[leading] is not None and y is not None:pairs.append((r[leading],y))
        if len(pairs)<minimum_pairs:continue
        x,y=zip(*pairs)
        if statistics.pvariance(x)==0 or statistics.pvariance(y)==0:continue
        valid.append((lag,statistics.correlation(x,y),len(pairs)))
    if not valid:return {'best_lag_months':None,'best_correlation':None,'n_pairs':None}
    best=sorted(valid,key=lambda r:(-r[1],r[0]))[0]
    return dict(zip(['best_lag_months','best_correlation','n_pairs'],best))


def build(config_path):
    config_path=Path(config_path).resolve();root=config_path.parent.parent
    config=yaml.safe_load(config_path.read_text())
    if config.get('previous_analytics'):
        from signalfusion.evaluation.corrected_case_studies import build as corrected_build
        return corrected_build(config_path)
    for key in ['project_config','analytics_config','analytics_run','integration_run','media_run','validation_run','repository_map','technology_map','output']:
        config[key]=root/config[key]
    techs=config['technologies']
    if not 3<=len(techs)<=5 or len(techs)!=len(set(techs)):raise ValueError('Case studies need three to five distinct technologies')
    output=config['output'];output.mkdir(parents=True,exist_ok=False)
    features=read_csv(config['integration_run']/'technology_monthly_features.csv')
    stored=read_csv(config['analytics_run']/'technology_scores.csv')
    metadata=json.loads((config['analytics_run']/'run.json').read_text())
    for path, expected in [(config['analytics_config'],metadata['config_sha256']),
                           (config['project_config'],metadata['project_config_sha256']),
                           (config['technology_map'],metadata['technology_map_sha256']),
                           (config['analytics_run']/'normalization_bounds.json',metadata['bounds_sha256'])]:
        if sha256(path)!=expected:raise ValueError(f'Baseline configuration checksum mismatch: {path}')
    analytical_config=yaml.safe_load(config['analytics_config'].read_text())
    if sha256(config['analytics_run']/'technology_scores.csv')!=metadata['artifacts']['technology_scores.csv']:
        raise ValueError('Baseline score checksum mismatch')
    integration=json.loads((config['integration_run']/'run.json').read_text())
    if sha256(config['integration_run']/'technology_monthly_features.csv')!=integration['output_sha256']:
        raise ValueError('Baseline feature checksum mismatch')
    bounds=json.loads((config['analytics_run']/'normalization_bounds.json').read_text())['bounds']
    scenarios={'baseline':score_rows(features,bounds)}
    # The independently reconstructed baseline must agree with the saved Spark results.
    for row in stored:
        for metric in ['R','D','M','TMI','TMI_Change_3M','Hype_Gap']:
            a=scenarios['baseline'][row['technology_id'],row['month']][metric]
            b=None if row[metric]=='' else float(row[metric])
            if (a is None)!=(b is None) or (a is not None and not math.isclose(a,b,abs_tol=1e-8)):
                raise ValueError('Case-study baseline differs from saved scores')
    articles=read_csv(config['media_run']/'media_articles.csv')
    if sha256(config['media_run']/'media_articles.csv')!=metadata['media_articles_sha256']:
        raise ValueError('Case-study article source differs from the analytical baseline')
    coverage=read_csv(config['media_run']/'media_coverage.csv')
    template=[{k:r[k] for k in ['technology_id','month']} for r in features]
    proposed=read_csv(config['validation_run']/'proposed_media_exclusions.csv')
    flags=read_csv(config['validation_run']/'temporal_and_metadata_flags.csv')
    known_old=[dict(technology_id=r['technology_id'],url_norm=r['record_id']) for r in flags
               if r['source']=='media' and r['flag']=='pre_window_publisher_date']
    exclusion_sets={'reviewed_media_exclusions':proposed,
                    'reviewed_exclusions_plus_known_old_article':proposed+known_old}
    refits={}
    if {s['id'] for s in config['scenarios']}!=set(exclusion_sets):
        raise ValueError('Case-study scenario IDs differ from the defined protocol')
    for name,excluded in exclusion_sets.items():
        monthly=build_monthly(template,exclude_reviewed(articles,excluded),coverage)
        mapped={(r['technology_id'],r['month']):r for r in monthly}
        changed=[dict(r,**{k:v for k,v in mapped[r['technology_id'],r['month']].items() if k not in ('technology_id','month','coverage_status')}) for r in features]
        scenarios[name]=score_rows(changed,bounds)
        logs=[math.log1p(int(r['unique_articles'])) for r in changed if r['unique_articles']!='']
        p5,p95=(quantile(logs,analytical_config['normalization'][key])
                for key in ['lower_percentile','upper_percentile'])
        refits[name]={'excluded_records':len(excluded),'hypothetical_M_p5_log':p5,'hypothetical_M_p95_log':p95,
                      'M_bounds_equal_baseline':math.isclose(p5,bounds['M']['p5_log'],abs_tol=1e-12) and math.isclose(p95,bounds['M']['p95_log'],abs_tol=1e-12)}
    if not set(techs)<={r['technology_id'] for r in features}:raise ValueError('Unknown case technology')
    repositories=read_csv(config['repository_map'])
    names={r['technology_id']:r['canonical_name'] for r in read_csv(config['technology_map'])}
    final_month=max(r['month'] for r in features);comparison=[];lag_comparison=[];facts={}
    for tech in techs:
        baseline=sorted([r for (t,m),r in scenarios['baseline'].items() if t==tech],key=lambda r:r['month'])
        facts[tech]={'canonical_name':names[tech],'publication_total':sum(int(r['publication_count']) for r in baseline),
                     'observed_push_events_lower_bound':sum(int(r['observed_push_events']) for r in baseline),
                     'observed_articles_lower_bound':sum(int(r['observed_unique_articles']) for r in baseline),
                     'repository_count':sum(r['technology_id']==tech for r in repositories),
                     'TMI_known_months':sum(r['TMI'] is not None for r in baseline),
                     'start':baseline[0], 'three_month_baseline':scenarios['baseline'][tech,shifted(final_month,-3)],'latest':baseline[-1]}
        write_csv(output/(tech+'_monthly_evidence.csv'),baseline,list(baseline[0]))
        for scenario,rows in scenarios.items():
            latest=rows[tech,final_month]
            comparison.append(dict(scenario=scenario,technology_id=tech,month=final_month,
                **{c:latest[c] for c in ['TMI','TMI_Change_3M','Hype_Gap','R','D','M']}))
            for pair,lead,follow in PAIRS:
                lag_comparison.append(dict(scenario=scenario,technology_id=tech,pair=pair,**lag_summary(
                    rows,tech,lead,follow,
                    maximum_lag=analytical_config['lead_lag']['maximum_lag_months'],
                    minimum_pairs=analytical_config['lead_lag']['minimum_pairs'])))
        facts[tech]['three_month_contributions']={c:(baseline[-1][c]-facts[tech]['three_month_baseline'][c])/3 for c in ['R','D','M']}
    write_json(output/'case_facts.json',facts)
    write_csv(output/'sensitivity_latest.csv',comparison,list(comparison[0]))
    write_csv(output/'lag_sensitivity.csv',lag_comparison,list(lag_comparison[0]))
    sensitivity_rows=[dict(scenario=name,technology_id=t,month=m,
                          **{key:r[key] for key in ['unique_articles','observed_unique_articles','R','D','M','TMI','TMI_Change_3M','Hype_Gap']})
                      for name,data in scenarios.items() for (t,m),r in sorted(data.items()) if t in techs]
    write_csv(output/'sensitivity_monthly.csv',sensitivity_rows,list(sensitivity_rows[0]))
    write_json(output/'sensitivity_protocol.json',{'purpose':'Counterfactual diagnostics only; active data, dictionary, bounds and scores remain unchanged.',
        'scenarios':refits,'fixed_baseline_bounds':bounds,
        'unresolved':['Thirteen semantic research misses are not automatically added.','Four unclear media records are not removed.',
                      'Removing one known-old article does not constitute a complete publisher-date audit.'],
        'scenario_not_a_fresh_holdout_validation':True})
    render_plots(scenarios,techs,names,output)
    write_json(output/'run.json',{'step':24,'status':'provisional_case_study_evidence','technologies':techs,
         'baseline':str(config['analytics_run']), 'source_quality_findings_open':True,'independent_team_validation_complete':False,
         'input_sha256':{str(p):sha256(p) for p in [config_path,config['analytics_config'],config['project_config'],
             config['repository_map'],config['technology_map'],config['analytics_run']/'normalization_bounds.json',
             config['media_run']/'media_coverage.csv',config['analytics_run']/'technology_scores.csv',
             config['integration_run']/'technology_monthly_features.csv',config['media_run']/'media_articles.csv',
             config['validation_run']/'proposed_media_exclusions.csv',config['validation_run']/'temporal_and_metadata_flags.csv']},
         'artifacts':{p.name:sha256(p) for p in sorted(output.iterdir()) if p.is_file()}})
    return output


def render_plots(scenarios,techs,names,output,comparison=False):
    os.environ.setdefault('MPLCONFIGDIR',str(Path('data/cache/matplotlib').resolve()))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    palette={'R':'#2563aa','D':'#17835b','M':'#c86b16'}
    styles={'baseline':('#202b38','-','Baseline'),
            'reviewed_media_exclusions':('#ae397b','--','Five reviewed exclusions'),
            'reviewed_exclusions_plus_known_old_article':('#8a6f00',':','Also exclude one known-old article')}
    if comparison:
        styles['baseline']=('#202b38','-','Current corrected version')
        styles['previous_version']=('#ae397b','--','Previous v1.0.0 version')
    for tech in techs:
        rows=sorted([r for (t,m),r in scenarios['baseline'].items() if t==tech],key=lambda r:r['month'])
        dates=[date.fromisoformat(r['month']) for r in rows]
        value=lambda x:math.nan if x is None else x
        fig,axes=plt.subplots(4,1,figsize=(11.5,11.5),sharex=True)
        for c,color in palette.items():axes[0].plot(dates,[value(r[c]) for r in rows],color=color,label=c,lw=1.8)
        axes[0].set_ylim(-3,103);axes[0].set_ylabel('R / D / M');axes[0].legend(loc='upper left',ncol=3)
        for ax,metric in zip(axes[1:],['TMI','TMI_Change_3M','Hype_Gap']):
            previous=[]
            for scenario,data in scenarios.items():
                points=[data[tech,r['month']][metric] for r in rows]
                if scenario!='baseline' and points in previous:continue
                previous.append(points)
                color,style,label=styles[scenario]
                ax.plot(dates,[value(x) for x in points],color=color,ls=style,label=label,lw=1.8)
            ax.set_ylabel({'TMI':'TMI','TMI_Change_3M':'3-Month TMI Change','Hype_Gap':'Hype Gap'}[metric]);ax.legend(loc='best',fontsize=8)
            ax.axhline(0,color='#a4adb8',lw=.7)
        axes[1].set_ylim(-3,103);axes[2].set_ylim(-103,103);axes[3].set_ylim(-103,103)
        for ax in axes:
            ax.grid(axis='y',alpha=.18)
            for r in rows:
                if r['all_sources_complete'].lower()=='false':
                    d=date.fromisoformat(r['month']);ax.axvspan(d,date(d.year+(d.month==12),d.month%12+1,1),color='#d8dde3',alpha=.35,zorder=-1)
        axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=4));axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        fig.suptitle(f'{tech} · {names[tech]}',fontsize=15,y=.995)
        caption=('CORRECTED · Independent review pending · gray = unknown coverage · dashed = previous version, with its own bounds'
                 if comparison else 'PROVISIONAL · Nov 2024–Oct 2026 · gray bands = unknown coverage · dashed lines = sensitivity, not revised data')
        fig.text(.5,.966,caption,ha='center',fontsize=8.5)
        fig.tight_layout(rect=(0,0,1,.945));fig.savefig(output/(tech+'_case.png'),dpi=155);plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',default='config/case_studies.yml');a=p.parse_args();print(build(a.config))


if __name__=='__main__':main()
