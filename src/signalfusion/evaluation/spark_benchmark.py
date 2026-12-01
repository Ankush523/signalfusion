"""Measured Spark storage/layout experiment on real, unreplicated GH Archive hours."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import platform
import random
import statistics
import time
import yaml
from pyspark.sql import SparkSession, functions as F, types as T
from signalfusion.io import sha256, write_csv, write_json

COLUMNS=['event_id','event_type','repo_id','repo_name','actor_id','created_at','month','source']
SCHEMA=T.StructType([T.StructField(c,T.StringType(),True) for c in COLUMNS])
RAW_SCHEMA=T.StructType([
    T.StructField('id',T.StringType()),T.StructField('type',T.StringType()),
    T.StructField('created_at',T.StringType()),
    T.StructField('repo',T.StructType([T.StructField('id',T.StringType()),T.StructField('name',T.StringType())])),
    T.StructField('actor',T.StructType([T.StructField('id',T.StringType())]))])


def result_digest(rows):
    return hashlib.sha256(json.dumps(sorted([r.asDict() for r in rows],key=lambda r:json.dumps(r,sort_keys=True)),sort_keys=True).encode()).hexdigest()


def event_metrics(directory):
    """Attribute task metrics to job groups through JobStart's stage membership."""
    stage_groups=defaultdict(set); tasks=[]
    for path in sorted(Path(directory).rglob('*')):
        if not path.is_file() or path.name.startswith('.'):continue
        with path.open() as stream:
            for line in stream:
                e=json.loads(line)
                if e['Event']=='SparkListenerJobStart':
                    group=(e.get('Properties') or {}).get('spark.jobGroup.id')
                    if group:
                        for s in e['Stage IDs']:stage_groups[s].add(group)
                if e['Event']=='SparkListenerTaskEnd':tasks.append(e)
    output={}
    for e in tasks:
        for group in stage_groups[e['Stage ID']]:
            m=output.setdefault(group,dict(stages=set(),tasks=0,input_bytes=0,shuffle_read_bytes=0,shuffle_write_bytes=0))
            m['stages'].add(e['Stage ID']);m['tasks']+=1
            t=e.get('Task Metrics',{});m['input_bytes']+=t.get('Input Metrics',{}).get('Bytes Read',0)
            sr=t.get('Shuffle Read Metrics',{})
            m['shuffle_read_bytes']+=sr.get('Remote Bytes Read',0)+sr.get('Local Bytes Read',0)
            m['shuffle_write_bytes']+=t.get('Shuffle Write Metrics',{}).get('Shuffle Bytes Written',0)
    for value in output.values():value['stages']=len(value['stages'])
    return output


def run(config_path):
    config_path=Path(config_path).resolve();root=config_path.parent.parent
    c=yaml.safe_load(config_path.read_text());out=root/c['output'];out.mkdir(parents=True,exist_ok=False)
    data=root/c['datasets'];data.mkdir(parents=True,exist_ok=False)
    logs=data/'spark_events';logs.mkdir()
    paths=[root/p for p in c['source_files']]
    inputs={str(p.relative_to(root)):dict(bytes=p.stat().st_size,sha256=sha256(p)) for p in paths}
    import os,sys
    os.environ.setdefault('SPARK_LOCAL_IP','127.0.0.1');os.environ.setdefault('PYSPARK_PYTHON',sys.executable)
    spark=(SparkSession.builder.master(c['spark']['master']).appName('SignalFusion-Step25')
      .config('spark.ui.enabled','false').config('spark.eventLog.enabled','true')
      .config('spark.eventLog.dir',logs.as_uri()).config('spark.eventLog.compress','false')
      .config('spark.sql.adaptive.enabled','false').config('spark.sql.session.timeZone','UTC')
      .config('spark.sql.shuffle.partitions',c['spark']['shuffle_partitions']).getOrCreate())
    spark.sparkContext.setLogLevel('WARN');timings=[];storage=[];rng=random.Random(c['seed'])
    version=spark.version
    try:
      for scale in c['scales']:
        count=scale['file_count']
        if not 1<=count<=len(paths):raise ValueError('Invalid file count')
        raw=spark.read.schema(RAW_SCHEMA).option('mode','FAILFAST').json([str(p) for p in paths[:count]])
        source=raw.select(F.col('id').alias('event_id'),F.col('type').alias('event_type'),
          F.col('repo.id').alias('repo_id'),F.col('repo.name').alias('repo_name'),F.col('actor.id').alias('actor_id'),
          'created_at',F.concat(F.substring('created_at',1,7),F.lit('-01')).alias('month'),F.lit('gharchive').alias('source')).cache()
        n=source.count();selected_month=source.agg(F.min('month')).first()[0]
        # Reject malformed records rather than silently deriving a false partition.
        if source.filter(F.col('event_id').isNull()|~F.col('month').rlike(r'^\d{4}-\d{2}-01$')).limit(1).count():raise ValueError('Malformed event projection')
        layouts=['csv','parquet','partitioned_parquet']
        def read(layout):
            path=str(data/scale['id']/layout)
            if layout=='csv':return spark.read.schema(SCHEMA).option('header','true').option('escape','"').option('mode','FAILFAST').csv(path)
            return spark.read.option('basePath',path).parquet(path).select(
                *[F.col(column).cast('string').alias(column) for column in COLUMNS])
        for layout in layouts:
            target=data/scale['id']/layout;t=time.perf_counter()
            writer=source.coalesce(c['spark']['shuffle_partitions']).write.mode('error')
            if layout=='csv':writer.option('header','true').option('escape','"').csv(str(target))
            elif layout=='parquet':writer.option('compression','snappy').parquet(str(target))
            else:writer.partitionBy('month').option('compression','snappy').parquet(str(target))
            elapsed=time.perf_counter()-t
            restored=read(layout)
            if restored.dtypes!=source.dtypes:raise ValueError('Round trip changed projection types')
            if source.exceptAll(restored).limit(1).count() or restored.exceptAll(source).limit(1).count():raise ValueError(f'Round trip changed records: {layout}')
            files=[p for p in target.rglob('part-*') if p.is_file()]
            storage.append(dict(scale=scale['id'],layout=layout,rows=n,raw_gzip_bytes=sum(p.stat().st_size for p in paths[:count]),
              data_bytes=sum(p.stat().st_size for p in files),data_files=len(files),write_seconds=elapsed,round_trip_verified=True,
              source_hours=count,selective_month=selected_month))
        source.unpersist(blocking=True);spark.catalog.clearCache()
        def query(layout,kind):
            frame=read(layout)
            if kind=='selective_month':frame=frame.filter(F.col('month')==selected_month)
            return frame.groupBy('month','event_type').agg(F.count('*').alias('events'),F.countDistinct('repo_id').alias('repos'))
        expected={};orders=[]
        for iteration in range(-c['warmups'],c['trials']):
          order=[(a,b) for a in layouts for b in ['full_scan','selective_month']];rng.shuffle(order)
          orders.append(dict(iteration=iteration,order=order))
          for layout,kind in order:
            group=f"{scale['id']}-{layout}-{kind}-{iteration}"
            spark.sparkContext.setJobGroup(group,group)
            start=time.perf_counter();frame=query(layout,kind)
            plan=frame._jdf.queryExecution().executedPlan().toString()
            rows=frame.collect();elapsed=time.perf_counter()-start;digest=result_digest(rows)
            if kind in expected and digest!=expected[kind]:raise ValueError('Query results differ across layouts')
            expected[kind]=digest
            if iteration>=0:
                timings.append(dict(scale=scale['id'],layout=layout,query=kind,trial=iteration+1,seconds=elapsed,
                  job_group=group,result_sha256=digest,result_groups=len(rows)))
                (out/f'{group}.plan.txt').write_text(plan)
          spark.sparkContext.setJobGroup('', '')
        write_json(out/(scale['id']+'_orders.json'),orders)
      env=dict(spark_version=version,python=platform.python_version(),platform=platform.platform(),machine=platform.machine(),
        logical_cpus=os.cpu_count(),spark_config=c['spark'],adaptive_execution=False)
    finally:spark.stop()
    observed=event_metrics(logs)
    for row in timings:
        if row['job_group'] not in observed:raise ValueError('Missing measured Spark task metrics')
        row.update(observed[row['job_group']])
    summary=[]
    for scale in c['scales']:
      for layout in ['csv','parquet','partitioned_parquet']:
       for query in ['full_scan','selective_month']:
        rows=[r for r in timings if (r['scale'],r['layout'],r['query'])==(scale['id'],layout,query)]
        summary.append(dict(scale=scale['id'],layout=layout,query=query,trials=len(rows),
          median_seconds=statistics.median(r['seconds'] for r in rows),min_seconds=min(r['seconds'] for r in rows),max_seconds=max(r['seconds'] for r in rows),
          **{f'median_{k}':statistics.median(r[k] for r in rows) for k in ['input_bytes','stages','tasks','shuffle_read_bytes','shuffle_write_bytes']}))
    for filename,rows in [('trials.csv',timings),('storage.csv',storage),('summary.csv',summary)]:write_csv(out/filename,rows,list(rows[0]))
    write_json(out/'run.json',dict(step=25,status='measured',inputs=inputs,config_sha256=sha256(config_path),environment=env,
      projection=COLUMNS,replication=False,round_trips_verified=True,queries_equal=True,
      event_logs=str(logs.relative_to(root)),limitations=['Local warm-process benchmark; filesystem cache is not flushed.',
      'CSV and Parquet encode the same eight-column projection, not the full raw JSON payload.',
      'One vs three actual source hours is a bounded scaling experiment, not cluster-scale validation.',
      'Write timings are single observations after source cache materialization; query medians use three shuffled-order trials.',
      'Task input bytes reflect Spark/Hadoop counters, not physical disk reads; stage/task totals include measured attempts.'],
      artifacts={p.name:sha256(p) for p in out.iterdir() if p.is_file()}))
    print(out)


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='config/benchmark.yml');a=p.parse_args();run(a.config)
if __name__=='__main__':main()
