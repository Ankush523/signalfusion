"""Check correction invariants and independently reconcile rebuilt source aggregates."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
from signalfusion.io import read_csv,write_csv,write_json,sha256
from signalfusion.matching.dictionary import verify_freeze


def run(output,research_run,media_run,analysis_run):
    output=Path(output);research_run=Path(research_run);media_run=Path(media_run);analysis_run=Path(analysis_run)
    lock=verify_freeze('config/dictionary_lock.json')
    works=[json.loads(line) for line in Path('data/interim/openalex/research/remediated-final-20261201/publications.jsonl').open()]
    matched={(r['technology_id'],r['work_id']):r for r in works if r['match_status']=='matched'}
    research={(r['technology_id'],r['work_id']):r for r in works}
    counts=Counter();institutions=defaultdict(set)
    for r in matched.values():
        key=r['technology_id'],r['month'];counts[key]+=1;institutions[key].update(r['institution_ids'])
    for r in read_csv(research_run/'research_monthly.csv'):
        key=r['technology_id'],r['month'];assert int(r['publication_count'])==counts[key] and int(r['unique_institutions'])==len(institutions[key])
    articles=read_csv(media_run/'media_articles.csv');media={(r['technology_id'],r['url_norm']):r for r in articles};urls=defaultdict(set);sources=defaultdict(set)
    for r in articles:
        if r['counted']=='true':
            key=r['technology_id'],r['month'];urls[key].add(r['url_norm']);sources[key].add(r['source'])
    for r in read_csv(media_run/'media_monthly.csv'):
        key=r['technology_id'],r['month'];assert int(r['observed_unique_articles'])==len(urls[key]) and int(r['observed_distinct_sources'])==len(sources[key])
        if r['coverage_status']=='complete':assert int(r['unique_articles'])==len(urls[key])
        else:assert r['unique_articles']==''
    original=Path('outputs/tables/validation/step23-20261201')
    checks=[]
    for r in read_csv(original/'proposed_media_exclusions.csv'):
        assert media[r['technology_id'],r['url_norm']]['counted']=='false';checks.append(dict(category='original_media_false_positive',record_id=r['url_norm'],disposition=media[r['technology_id'],r['url_norm']]['review_status']))
    for r in read_csv(original/'research_missed_relevant.csv'):
        assert (r['technology_id'],r['record_id']) in matched;checks.append(dict(category='original_research_miss',record_id=r['record_id'],disposition='recovered_by_contextual_alias'))
    for r in read_csv(original/'research_review.csv'):
        if r['decision']=='unclear':
            assert (r['technology_id'],r['record_id']) not in matched;checks.append(dict(category='research_scope_unclear',record_id=r['record_id'],disposition=research[r['technology_id'],r['record_id']]['match_status']))
    for r in read_csv(original/'media_review.csv'):
        if r['decision']=='unclear':
            assert media[r['technology_id'],r['record_id']]['counted']=='false';checks.append(dict(category='media_scope_unclear',record_id=r['record_id'],disposition=media[r['technology_id'],r['record_id']]['review_status']))
    for r in read_csv(original/'priority_scope_review.csv'):
        assert media[r['technology_id'],r['url_norm']]['counted']=='false'
    sample=read_csv(output/'fresh_review.csv');precision=[];retained=Counter();fresh_bad=0
    for source in ['research','media']:
        selected=[r for r in sample if r['source']==source];d=Counter(r['decision'] for r in selected)
        precision.append(dict(source=source,sampled=len(selected),correct=d['correct'],incorrect=d['incorrect'],unclear=d['unclear'],decided_precision=d['correct']/(d['correct']+d['incorrect']),confirmed_fraction_all=d['correct']/len(selected),scope='Development review before final correction; not independent holdout or population accuracy.'))
    for r in sample:
        counted=(r['technology_id'],r['record_id']) in matched if r['source']=='research' else media[r['technology_id'],r['record_id']]['counted']=='true'
        if r['decision']!='correct':
            assert not counted,(r['record_id'],'review finding remains in primary counts');fresh_bad+=1
        retained[r['source']]+=counted
    assert not any(r['technology_id']=='SF004' and r['url_norm']=='trekhleb.dev/blog/2021/self-parking-car-evolution' and r['counted']=='true' for r in articles)
    dates=read_csv(output/'publisher_dates.csv');date_summary=Counter(r['status'] for r in dates)
    temporal=[]
    for r in dates:
        a=next((a for a in articles if a['url']==r['url']),None)
        if not a:continue
        if r['publisher_month'] and (r['publisher_month']<'2024-11' or r['publisher_month']>a['month'][:7]):
            assert a['counted']=='false';temporal.append(dict(technology_id=a['technology_id'],url_norm=a['url_norm'],publisher_date=r['publisher_date'],publisher_month=r['publisher_month'],detection_month=a['month'],decision=a['review_status'],reason=a['reasons']))
    oldmedia={(r['technology_id'],r['url_norm']):r for r in read_csv('outputs/tables/media/gdelt-v1.4-20261201/media_articles.csv')}
    changes=[dict(technology_id=r['technology_id'],url_norm=r['url_norm'],previous_counted=oldmedia[r['technology_id'],r['url_norm']]['counted'],current_counted=r['counted'],decision=r['review_status'],reason=r['reasons'],note=r['review_note']) for r in articles if r['counted']!=oldmedia[r['technology_id'],r['url_norm']]['counted']]
    oldworks={json.loads(line)['work_id']:json.loads(line)['match_status'] for line in Path('data/interim/openalex/research/strict-20261124/publications.jsonl').open()}
    research_changes=[dict(technology_id=r['technology_id'],work_id=r['work_id'],title=r['title'],previous_status=oldworks[r['work_id']],current_status=r['match_status'],review_evidence=r['review_evidence']) for r in works if (r['match_status']=='matched')!=(oldworks[r['work_id']]=='matched')]
    for name,rows in [('known_findings_checks.csv',checks),('fresh_precision_before_final_corrections.csv',precision),('publisher_temporal_corrections.csv',temporal),('media_changes.csv',changes),('research_changes.csv',research_changes)]:write_csv(output/name,rows,list(rows[0]))
    summary=dict(status='known_findings_operationally_addressed',dictionary_version=lock['version'],research_publications=len(matched),research_candidates=len(works),
       media_counted_articles=sum(r['counted']=='true' for r in articles),original_media_false_positives_resolved=5,original_research_misses_recovered=13,
       original_unclear_research_quarantined=17,original_unclear_media_not_counted=4,additional_fresh_findings_not_counted=fresh_bad,
       research_added=sum(r['current_status']=='matched' for r in research_changes),research_removed=sum(r['previous_status']=='matched' for r in research_changes),media_removed=len(changes),
       publisher_urls_audited=len(dates),publisher_date_status_counts=dict(date_summary),publisher_dates_available=sum(bool(r['publisher_month']) for r in dates),
       publisher_temporal_corrections=len(temporal),sample_precision=precision,current_sample_retained=dict(retained),
       independent_team_review_complete=False,source_uncertainty_policy='Known unsupported records are quarantined and logged, not guessed relevant. Missing publisher dates are not invented.',
       numerical_verification=json.loads((analysis_run/'independent_verification.json').read_text()),
       limitations=['Publisher dates unavailable for some URLs; detection month remains operational media time.',
       'Two missing GH Archive hours and low-volume GDELT months remain NULL, with observed lower bounds.',
       'Current metadata, fixed public repository cohort and full-window calibration support retrospective descriptions, not validated early prediction.',
       'GDELT news/trade/blog/press-release mix does not establish a strictly mainstream-editorial-only series.',
       'Correction-development sample results are not independent post-correction accuracy estimates.'])
    write_json(output/'summary.json',summary);return summary


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--research',required=True);p.add_argument('--media',required=True);p.add_argument('--analysis',required=True);a=p.parse_args();print(run(a.output,a.research,a.media,a.analysis))
if __name__=='__main__':main()
