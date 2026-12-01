"""Independent scalar/Pearson audit of the saved Spark analytical outputs."""
import argparse
from datetime import date
import json
import math
from pathlib import Path
import statistics

from signalfusion.io import read_csv, write_json


def shifted(month, offset):
    d = date.fromisoformat(month)
    absolute = d.year*12+d.month-1+offset
    return date(absolute//12,absolute%12+1,1).isoformat()


def quantile(values, percentile):
    ordered = sorted(values)
    position = (len(ordered)-1)*percentile
    low,high = math.floor(position),math.ceil(position)
    return ordered[low]+(ordered[high]-ordered[low])*(position-low)


def verify(analysis_directory, integration_directory, minimum_pairs=8):
    analysis_directory, integration_directory = Path(analysis_directory),Path(integration_directory)
    features = {(r['technology_id'],r['month']):r for r in read_csv(integration_directory/'technology_monthly_features.csv')}
    scores = {(r['technology_id'],r['month']):r for r in read_csv(analysis_directory/'technology_scores.csv')}
    if set(features) != set(scores):raise ValueError('Scored calendar differs from source features')
    bounds = json.loads((analysis_directory/'normalization_bounds.json').read_text())['bounds']
    checks = 0
    max_error = 0.
    def equal(actual,expected):
        nonlocal checks,max_error
        checks += 1
        value = float(actual) if actual not in ('',None) else None
        if expected is None:
            if value is not None:raise ValueError('Expected unknown value')
        elif value is None or not math.isclose(value,expected,abs_tol=1e-8,rel_tol=1e-10):
            raise ValueError(f'Analytical mismatch: {value} vs {expected}')
        else:max_error=max(max_error,abs(value-expected))
    expected = {}
    for component,metric in [('R','publication_count'),('D','push_events'),('M','unique_articles')]:
        logs = [math.log1p(int(r[metric])) for r in features.values() if r[metric]!='']
        equal(bounds[component]['p5_log'],quantile(logs,.05))
        equal(bounds[component]['p95_log'],quantile(logs,.95))
        assert len(logs)==bounds[component]['reference_non_null_rows']
    for key,source in features.items():
        row = {}
        for component,metric in [('R','publication_count'),('D','push_events'),('M','unique_articles')]:
            b=bounds[component]
            value=None if source[metric]=='' else max(0.,min(100.,100*(math.log1p(int(source[metric]))-b['p5_log'])/(b['p95_log']-b['p5_log'])))
            row[component]=value
            equal(scores[key][component],value)
        complete=all(v is not None for v in row.values())
        row['TMI']=sum(row.values())/3 if complete else None
        row['Hype_Gap']=row['M']-(row['R']+row['D'])/2 if complete else None
        equal(scores[key]['TMI'],row['TMI']);equal(scores[key]['Hype_Gap'],row['Hype_Gap'])
        expected[key]=row
    for key,row in expected.items():
        previous=expected.get((key[0],shifted(key[1],-3)),{}).get('TMI')
        change=row['TMI']-previous if row['TMI'] is not None and previous is not None else None
        row['TMI_Change_3M']=change
        equal(scores[key]['TMI_Change_3M'],change)
    ranking=read_csv(analysis_directory/'emerging_ranking.csv')
    latest=max(k[1] for k in features)
    eligible=[(k,v) for k,v in expected.items() if k[1]==latest and v['TMI'] is not None and v['TMI']>=30 and v['TMI_Change_3M'] is not None]
    eligible.sort(key=lambda item:(-item[1]['TMI_Change_3M'],item[0][0]))
    if [r['technology_id'] for r in ranking]!=[k[0] for k,v in eligible]:raise ValueError('Ranking eligibility/order mismatch')
    curves=read_csv(analysis_directory/'lead_lag_correlations.csv')
    components={'research_to_developer':('R','D'),'research_to_media':('R','M'),'developer_to_media':('D','M')}
    for result in curves:
        xcomp,ycomp=components[result['pair']];tech=result['technology_id'];lag=int(result['lag_months'])
        pairs=[]
        for key,row in expected.items():
            if key[0]!=tech:continue
            following=expected.get((tech,shifted(key[1],lag)),{}).get(ycomp)
            if row[xcomp] is not None and following is not None:pairs.append((row[xcomp],following))
        if len(pairs)!=int(result['n_pairs']):raise ValueError('Lag pair count mismatch')
        value=None
        if len(pairs)>=minimum_pairs:
            xs,ys=zip(*pairs)
            if statistics.pvariance(xs)>0 and statistics.pvariance(ys)>0:value=statistics.correlation(xs,ys)
        equal(result['correlation'],value)
    for best in read_csv(analysis_directory/'lead_lag_summary.csv'):
        valid=[r for r in curves if r['technology_id']==best['technology_id'] and r['pair']==best['pair'] and r['correlation']!='']
        peak=max((float(r['correlation']) for r in valid),default=None)
        equal(best['best_correlation'],peak)
        if peak is not None:
            selected=next(r for r in valid if r['lag_months']==best['best_lag_months'])
            equal(selected['correlation'],peak)
    report={'status':'passed','method':'Independent Python math/linear quantile/statistics.correlation replay',
            'feature_rows':len(features),'numerical_checks':checks,'lag_curves_checked':len(curves),
            'maximum_absolute_error':max_error,'as_of_month':latest,
            'scope':'Equation/storage/calendaring validation; not independent source matching or predictive validation.'}
    write_json(analysis_directory/'independent_verification.json',report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--analysis',required=True)
    parser.add_argument('--integration',required=True)
    args=parser.parse_args()
    print(verify(args.analysis,args.integration))


if __name__=='__main__':main()
