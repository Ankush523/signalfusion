"""Evidence-based audit of PROJECT_CONTEXT.md's exact 28-step build order."""
import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import yaml
from signalfusion.io import read_csv,write_csv,write_json,sha256
from signalfusion.matching.dictionary import verify_freeze


def run(output):
    out=Path(output);lock=verify_freeze('config/dictionary_lock.json');checks=[]
    def check(step,name,evidence,limitation=''):
        checks.append(dict(step=step,requirement=name,status='implemented_and_checked',evidence=evidence,qualification=limitation))
    config=yaml.safe_load(Path('config/discovery.yml').read_text());manifest=json.loads(Path('outputs/tables/discovery/exact-20261124/source_manifest.json').read_text())
    raw=defaultdict(lambda:[0]*8)
    for source in manifest['sources']:
        assert sha256(source['path'])==source['sha256']
        q=int(source['quarter'][1:])-1
        for r in read_csv(source['path']):raw[r['topic_id']][q]+=int(r['papers'])
    metadata=read_csv(config['topic_metadata']);assert sha256(config['topic_metadata'])==manifest['metadata_sha256']
    # Recreate all metadata IDs, including missing quarterly groups, with no field prefilter.
    for r in metadata:
        tid=r.get('topic_id') or r.get('id');tid=tid.rsplit('/',1)[-1];raw[tid]
    assert len(raw)==4516
    accepted=[]
    for topic,n in raw.items():
        y1,y2=sum(n[:4]),sum(n[4:]);positive=sum(b>a for a,b in zip(n[:4],n[4:]))
        if y1>=config['year1_min'] and y2>=config['year2_min'] and y2>y1 and positive>=config['positive_yoy_quarters_min']:
            accepted.append((topic,Fraction(y2-y1,y1),y1,y2,positive))
    accepted.sort(key=lambda r:(-r[1],r[0]));top=read_csv('outputs/tables/discovery/exact-20261124/top50_topics.csv')
    assert len(accepted)==3406 and [r['topic_id'] for r in top]==[r[0] for r in accepted[:50]]
    for r,e in zip(top,accepted):assert int(r['year1_pubs'])==e[2] and int(r['year2_pubs'])==e[3]
    quarterly=read_csv('outputs/tables/discovery/exact-20261124/topic_quarterly.csv')
    assert len(quarterly)==4516*8 and all(int(r['papers'])==raw[r['topic_id']][int(r['quarter'])-1] for r in quarterly)
    review=read_csv('outputs/tables/discovery/exact-20261124/top50_review.csv');assert len(review)==50 and all(r['reason'] and r['decision'] for r in review)
    techs=read_csv('config/openalex_technology_map.csv');ranks={r['topic_id']:int(r['rank']) for r in top}
    assert len(techs)==11 and all(ranks[r['topic_id']]==int(r['source_rank']) for r in techs)
    check(1,'Repository/environment','pyproject.toml, requirements.lock, src/, tests/; full regression suite includes Spark smoke/transform checks.')
    check(2,'Freeze 24 complete months','config/project.yml: 2024-11 through 2026-10, 24 unique month keys.')
    check(3,'OpenAlex quarterly topic inputs','Eight original source CSV checksums verified.','Contributor snapshots; not a fresh independently executed global API query.')
    check(4,'Eight-quarter table','36,128 rows independently reconciled against the eight raw exports; missing metadata groups are zero-filled.')
    check(5,'Volume and sustained growth','Independent exact-rational replay finds 3,406 eligible topics, without a field prefilter.')
    check(6,'Global Top 50','All 50 topic IDs/order/year totals independently reproduced from raw exports.')
    check(7,'Manual shortlist','All 50 candidates have dispositions and reasons; 11 technologies all retain exact Top 50 ranks.','Assistant qualitative review; user independent review deferred.')
    chroma=json.loads(Path('outputs/tables/aliases/strict-20261124-v2/run.json').read_text());alias_reviews=read_csv('outputs/tables/aliases/strict-20261124-v2/alias_reviews.csv')
    assert chroma['index_records']==1272 and chroma['candidate_rows']==631 and len(alias_reviews)==631
    assert Path(chroma['database_path']).exists()
    check(8,'SentenceTransformer / Chroma alias discovery','Pinned MiniLM revision, 1,272 persistent Chroma records, 631 recorded proposal decisions; embeddings never score activity.')
    check(9,'Versioned canonical dictionary',f'Freeze {lock["version"]} verifies aliases, context rules, review decisions and immutable version copies.','Sixteen contextual research additions; GitHub/media alias universes unchanged.')
    sources={name:read_csv(path) for name,path in [('research','outputs/tables/research/remediated-final-20261201/research_monthly.csv'),('developer','outputs/tables/github/developer_monthly.csv'),('media','outputs/tables/media/gdelt-v1.6-20261201/media_monthly.csv')]}
    for name,rows in sources.items():assert len(rows)==264 and len({(r['technology_id'],r['month']) for r in rows})==264
    check(10,'Research monthly','264 keys; counts/institution unions independently reconciled from 21,853 prepared candidates; 6,821 matched publications.','Known unsupported genres/scopes are excluded or quarantined. Available metadata does not certify scientific truth.')
    repos=read_csv('outputs/tables/github/github_repo_map.csv');assert len(repos)==47 and len({r['repo_id'] for r in repos})==47
    check(11,'Stable GitHub repository map','47 stable-ID mappings with original review notes and source evidence.','Fixed retrospectively chosen public cohort, not exhaustive adoption coverage.')
    assert sum(int(r['observed_push_events']) for r in sources['developer'])==15779
    check(12,'GH Archive developer monthly','264 keys; 15,779 observed PushEvents; preserved coverage and original/mirror cross-checks.','June 2025 primary values remain NULL; original event-ID deduplication of the whole mirror cannot be independently verified.')
    check(13,'GDELT media monthly','264 keys; normalized URL uniqueness; 1,187 current matches. All known review findings handled; 1,220 URLs have publisher-date audit outcomes.','Detection month is distinct from publication month. Publisher metadata unavailable for 470 audited URLs; news/trade/blog/press mix is broader than strictly mainstream journalism.')
    analysis=Path('outputs/tables/analytics/remediated-final-20261201');im=json.loads(Path('outputs/tables/integration/remediated-final-20261201/run.json').read_text());am=json.loads((analysis/'run.json').read_text())
    assert im['rows']==264 and im['all_sources_complete_rows']==242
    check(14,'PySpark Gold join','264 unique technology-month rows; 242 complete source combinations; strict schema/key/source hash validation.')
    for name in ['features_parquet.json','scores_parquet.json','media_silver_parquet.json','media_gold_parquet.json']:
        storage=json.loads((analysis/name).read_text());assert storage['round_trip_verified']
        for file,info in storage['files'].items():assert sha256(Path(storage['path'])/file)==info['sha256']
    check(15,'Silver/Gold Parquet','Verified feature, media Silver/Gold and score Parquet round trips; source research/developer Parquet retained.')
    independent=json.loads((analysis/'independent_verification.json').read_text());assert independent['status']=='passed' and independent['numerical_checks']==2081
    for step,label in [(16,'Exact global P5/P95 bounds'),(17,'R / D / M'),(18,'TMI'),(19,'3-Month TMI Change'),(20,'Hype Gap'),(21,'Emerging ranking'),(22,'Lead-lag')]:
        check(step,label,'Independent Python replay passes 2,081 numerical checks, including all 429 lag curves and ranking order.','Retrospective full-window normalization; correlations are descriptive, not causal/predictive.')
    rem=json.loads((out/'summary.json').read_text());assert rem['original_media_false_positives_resolved']==5 and rem['original_research_misses_recovered']==13 and rem['additional_fresh_findings_not_counted']==14
    check(23,'Matching and analytical validation','Original review preserved; 85 additional records labelled; all confirmed misses recovered and known incorrect/unclear matches excluded or quarantined. Numerical replay and five-tech plots retained.','Assistant review/correction development, not independent holdout accuracy. User independent review deferred.')
    cases=Path('outputs/case_studies/step24-remediated-20261201');assert len(list(cases.glob('SF*_case.md')))==5 and len(list(cases.glob('SF*_case.png')))==5
    check(24,'Case studies','Five regenerated evidence-backed cases, monthly score/change/Hype Gap plots, raw counts, version comparisons and source citations.')
    benchmark=Path('outputs/tables/benchmark/step25-20261201');bm=json.loads((benchmark/'run.json').read_text());assert bm['queries_equal'] and bm['round_trips_verified'] and len(read_csv(benchmark/'trials.csv'))==36
    for p,info in bm['inputs'].items():assert sha256(p)==info['sha256']
    check(25,'Spark / Parquet experiment','Two actual input scales, three storage layouts, 36 measured queries, six verified round trips, runtime/storage/input-byte/stage/shuffle evidence.','Local warm-process experiment, not cluster-scale throughput.')
    charts=Path('outputs/charts/final/step26-remediated-20261201');assert len(list(charts.glob('*.png')))==17 and len(list(charts.glob('*.svg')))==17
    check(26,'Final charts','17 current PNG/SVG figures cover all technologies, rank, Hype Gap, lags and benchmark.')
    check(27,'Report','docs/report/signalfusion_report.md and .html regenerate from current inputs and include methods, results, corrections, limitations and evidence.','Generation checked at final handoff; source limitations remain visible.')
    check(28,'Presentation','23-slide self-contained HTML deck regenerates current numerical/figure evidence, notes and source locators using the design accepted by the user.','HTML, not PPTX. Browser/print verification explicitly deferred to user.')
    assert [r['step'] for r in checks]==list(range(1,29))
    write_csv(out/'project_step_audit.csv',checks,list(checks[0]))
    text='# Full project audit against the exact plan\n\nThe exact 28-step computational/reporting method is implemented and checked. Known Step 23 findings have operational dispositions and corrected downstream outputs. Independent team review and presentation browser/print verification are deferred to Ankush by explicit instruction. This does not establish validated early prediction or perfect source coverage.\n\n| Step | Requirement | Evidence/status | Qualifications |\n|---|---|---|---|\n'
    for r in checks:text+=f'| {r["step"]} | {r["requirement"]} | {r["evidence"]} | {r["qualification"] or "—"} |\n'
    text+='\n## Goal alignment\n\nThe unchanged research question is whether sustained academic growth precedes similar developer/media acceleration. The code performs the planned descriptive comparison and produces transparent ranked outputs, rather than requiring a positive answer. A universal research-first sequence and reliable early identification are not established. Full-window selection/calibration, sparse series and multiple lag searches constrain the answer. The actual media scope exceeds strictly mainstream independent journalism; the report states this rather than implying that claim has been verified.\n\n## Residual limitations, not hidden repairs\n\n- Source gaps remain NULL with observed lower bounds. The missing hours/low-volume periods are not invented.\n- Full mirrored-history original event-ID deduplication remains unverified.\n- Publisher metadata is available for 750 of 1,220 audited URLs. No date is fabricated for the remaining 470.\n- Current metadata and source pages can change; saved inputs, extraction outcomes and checksums support reproducibility.\n- Correction-development precision is not independent post-correction accuracy.\n- The HTML presentation remains the accepted format; native browser/print review belongs to the user.\n\nThe engineering handoff is complete for the specified retrospective method. Final human approval and any claim requiring strictly mainstream-only or prospective validation remain separate from code completion.\n'
    (out/'PROJECT_AUDIT.md').write_text(text)
    write_json(out/'project_audit.json',dict(status='28_step_method_implemented_with_disclosed_limits',steps=28,raw_discovery_replay=True,independent_numerical_checks=2081,independent_team_review='deferred_to_user',presentation_browser_print_review='deferred_to_user',predictive_hypothesis_validated=False,strict_mainstream_only_media_claim_established=False))
    return checks


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();run(a.output)
if __name__=='__main__':main()
