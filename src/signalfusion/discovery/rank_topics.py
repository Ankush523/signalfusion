"""Frozen global topic-growth methodology; no scientific-field prefilter."""
from pathlib import Path

from pyspark.sql import functions as F

from signalfusion.discovery.openalex_topics import ingest
from signalfusion.io import write_csv,write_json


def rank(counts, config):
    wide=counts.groupBy('topic_id','topic_name','description','field','subfield').pivot('quarter',list(range(1,9))).sum('papers').fillna(0)
    for q in range(1,9):wide=wide.withColumnRenamed(str(q),f'q{q}_pubs')
    wide=wide.withColumn('year1_pubs',sum(F.col(f'q{q}_pubs') for q in range(1,5))).withColumn('year2_pubs',sum(F.col(f'q{q}_pubs') for q in range(5,9)))
    wide=wide.withColumn('growth_pct',F.when(F.col('year1_pubs')>0,100.0*(F.col('year2_pubs')-F.col('year1_pubs'))/F.col('year1_pubs')))
    for q in range(1,5):
        # Count growth directly. Zero -> positive counts as sustained growth.
        wide=wide.withColumn(f'q{q}_yoy_change',F.col(f'q{q+4}_pubs')-F.col(f'q{q}_pubs'))
    wide=wide.withColumn('positive_yoy_quarters',sum(F.when(F.col(f'q{q}_yoy_change')>0,1).otherwise(0) for q in range(1,5)))
    eligible=wide.filter((F.col('year1_pubs')>=config['year1_min']) & (F.col('year2_pubs')>=config['year2_min']) &
                         (F.col('year2_pubs')>F.col('year1_pubs')) & (F.col('positive_yoy_quarters')>=config['positive_yoy_quarters_min']))
    from pyspark.sql.window import Window
    eligible=eligible.withColumn('rank',F.row_number().over(Window.orderBy(F.desc('growth_pct'),F.asc('topic_id')))).orderBy('rank')
    return wide,eligible,eligible.limit(config['top_n'])


def run(spark,config,run_name):
    if Path(run_name).name!=run_name:raise ValueError('Invalid run name')
    output=config['paths']['outputs']/run_name;output.mkdir(parents=True,exist_ok=False)
    counts=ingest(spark,config,output).cache()
    all_topics,eligible,top=rank(counts,config)
    for name,frame in [('topic_quarterly',counts.orderBy('topic_id','quarter')),('topic_growth',all_topics.orderBy('topic_id')),('eligible_topics',eligible),('top50_topics',top)]:
        rows=[r.asDict() for r in frame.collect()]
        write_csv(output/(name+'.csv'),rows,frame.columns)
    top.write.parquet(str(config['paths']['silver']/run_name/'top50'))
    write_json(output/'run.json',{'all_topics':all_topics.count(),'eligible_topics':eligible.count(),'top50_rows':top.count(),
        'year1_min':config['year1_min'],'year2_min':config['year2_min'],'positive_yoy_quarters_min':config['positive_yoy_quarters_min'],
        'annual_growth_rule':'year2 > year1','ranking':'growth_pct descending, topic_id ascending for ties',
        'field_prefilter':False,'zero_baseline_quarter_growth_counted':True})
    counts.unpersist()
    return output
