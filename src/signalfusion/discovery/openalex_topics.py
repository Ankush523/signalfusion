"""Validated ingestion of complete supplied OpenAlex primary-topic exports."""
import calendar
from datetime import date
from pathlib import Path

import yaml
from pyspark.sql import functions as F

from signalfusion.config import months
from signalfusion.io import read_csv, sha256, write_json


def load_config(path):
    path = Path(path).resolve()
    data = yaml.safe_load(path.read_text())
    root = path.parent.parent
    data['quarter_template'] = str(root / data['quarter_template'])
    data['topic_metadata'] = root / data['topic_metadata']
    data['paths'] = {k:root/v for k,v in data['paths'].items()}
    calendar_months = list(months(data['start_month'],data['end_month']))
    if len(calendar_months)!=24 or date.fromisoformat(data['end_month'])>=date.today().replace(day=1):
        raise ValueError('Discovery requires 24 complete historical months')
    return data


def ingest(spark, config, output):
    metadata = read_csv(config['topic_metadata'])
    if len({r['topic_id'] for r in metadata})!=len(metadata):
        raise ValueError('Duplicate topic metadata IDs')
    known = {r['topic_id'] for r in metadata}
    records, sources, anomalies = [], [], []
    for q in range(1,9):
        path = Path(config['quarter_template'].format(quarter=q))
        rows=read_csv(path);seen=set()
        for row in rows:
            if row['quarter']!=f'Q{q}' or row['topic_id'] in seen:
                raise ValueError('Incorrect quarter label or duplicate topic ID')
            if not row['papers'].isdecimal():
                raise ValueError('Topic publication counts must be nonnegative integers')
            seen.add(row['topic_id'])
            records.append((row['topic_id'],row['topic_name'],q,int(row['papers'])))
            if row['topic_id'] not in known:
                anomalies.append({'topic_id':row['topic_id'],'quarter':f'Q{q}','reason':'topic_missing_from_metadata'})
        sources.append({'quarter':f'Q{q}','path':str(path),'sha256':sha256(path),'rows':len(rows),'publication_count':sum(int(r['papers']) for r in rows)})
    from signalfusion.io import write_csv
    write_csv(output/'metadata_anomalies.csv',anomalies,['topic_id','quarter','reason'])
    frame=spark.createDataFrame(records,'topic_id string, topic_name string, quarter int, papers long')
    # Include metadata topics with zero publications and preserve count-only IDs.
    all_ids=sorted(known|{r[0] for r in records})
    calendar_frame=spark.createDataFrame([(t,q) for t in all_ids for q in range(1,9)],'topic_id string, quarter int')
    meta=spark.createDataFrame([(r['topic_id'],r['topic_name'],r.get('description',''),r.get('field',''),r.get('subfield','')) for r in metadata],
                               'topic_id string, topic_name string, description string, field string, subfield string')
    names=frame.select('topic_id','topic_name').groupBy('topic_id').agg(F.min('topic_name').alias('export_topic_name'))
    counts=calendar_frame.join(frame.select('topic_id','quarter','papers'),['topic_id','quarter'],'left').fillna({'papers':0})
    counts=counts.join(meta,'topic_id','left').join(names,'topic_id','left').withColumn('topic_name',F.coalesce('topic_name','export_topic_name')).drop('export_topic_name')
    counts.write.mode('error').partitionBy('quarter').parquet(str(config['paths']['silver']/output.name/'quarterly_counts'))
    write_json(output/'source_manifest.json',{'source_kind':'user_supplied_complete_primary_topic_quarter_exports',
        'start_month':config['start_month'],'end_month':config['end_month'],'metadata_sha256':sha256(config['topic_metadata']),
        'sources':sources,'topic_universe':len(all_ids),'metadata_topics':len(known),'field_prefilter':False,
        'limitation':'Exports are frozen contributor inputs, not independently re-fetched API responses. Omitted topic-quarter groups are interpreted as zero, as in grouped OpenAlex exports.'})
    return counts
