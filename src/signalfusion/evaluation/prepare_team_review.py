"""Prepare deterministic, unlabeled Step 23 source-review queues."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

from signalfusion.io import read_csv, write_csv, write_json, sha256


def sample(rows, per_technology):
    grouped=defaultdict(list)
    for row in rows:grouped[row['technology_id']].append(row)
    return [r for tech in sorted(grouped)
            for r in sorted(grouped[tech],key=lambda r:hashlib.sha256(r['record_id'].encode()).hexdigest())[:per_technology]]


def prepare(research_path, github_path, media_path, media_candidates, output, per_technology=5):
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    base=lambda tech,identifier,text,url,kind:dict(technology_id=tech,record_id=identifier,text=text,url=url,
        review_kind=kind,decision='',reviewer='',reviewed_at='',notes='')
    research=[]
    with Path(research_path).open() as stream:
        for line in stream:
            r=json.loads(line)
            research.append(base(r['technology_id'],r['work_id'],r['title'],r['work_id'],
                                 'matched_for_precision' if r['match_status']=='matched' else 'unmatched_spot_check'))
    research=sample([r for r in research if r['review_kind']=='matched_for_precision'],per_technology)+sample(
        [r for r in research if r['review_kind']=='unmatched_spot_check'],per_technology)
    github=[base(r['technology_id'],r['repo_id'],r['full_name']+' — '+r['review_notes'],r['html_url'],
                 'matched_for_precision') for r in read_csv(github_path)]
    candidates={r['url']:r for r in read_csv(media_candidates)}
    media=[]
    for r in read_csv(media_path):
        if r['counted']=='true':
            candidate=candidates.get(r['url'],{})
            media.append(base(r['technology_id'],r['url_norm'],r['title']+' — '+candidate.get('description',''),
                              r['url'],'matched_for_precision'))
    media=sample(media,per_technology)
    for source,rows in [('research',research),('github',github),('media',media)]:
        write_csv(output/(source+'_review.csv'),rows,
                  ['technology_id','record_id','text','url','review_kind','decision','reviewer','reviewed_at','notes'])
    write_json(output/'manifest.json',{'status':'awaiting_independent_team_labels','selection':'Per-technology SHA256(record_id) order; no cherry-picked labels.',
        'sample_per_technology':per_technology,'research_rows':len(research),'github_rows':len(github),'media_rows':len(media),
        'input_sha256':{str(p):sha256(p) for p in [research_path,github_path,media_path,media_candidates]},
        'independent_validation_complete':False})
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ['research','github','media','media-candidates','output']:parser.add_argument('--'+key,required=True)
    parser.add_argument('--per-technology',type=int,default=5)
    a=parser.parse_args()
    print(prepare(a.research,a.github,a.media,a.media_candidates,a.output,a.per_technology))


if __name__=='__main__':main()
