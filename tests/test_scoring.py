"""Frozen equations, calendar alignment, pairwise lag direction and Parquet fidelity."""
import math
from datetime import date

import pytest
from pyspark.sql import functions as F

from signalfusion.scoring.normalize import fit_bounds, apply_bounds
from signalfusion.scoring.tmi import add_tmi, add_three_month_change
from signalfusion.scoring.hype_gap import add_hype_gap
from signalfusion.scoring.rank import rank_emerging
from signalfusion.scoring.lead_lag import analyze
from signalfusion.spark import session
from signalfusion.transform.persist_features import write_verified_parquet


@pytest.fixture(scope='module')
def spark():
    s = session({'spark': {'master': 'local[2]', 'shuffle_partitions': 2}})
    s.sparkContext.setLogLevel('ERROR')
    yield s
    s.stop()


def test_global_exact_percentiles_log_transform_and_fixed_reference(spark):
    # log1p values are 0,1,2,3. Linear P5=.15, P95=2.85 across BOTH technologies.
    rows = [('A', '2025-01-01', math.expm1(0)), ('A', '2025-02-01', math.expm1(1)),
            ('B', '2025-01-01', math.expm1(2)), ('B', '2025-02-01', math.expm1(3)),
            ('B', '2025-03-01', math.expm1(9))]
    frame = spark.createDataFrame(rows, 'technology_id string, month string, publication_count double').withColumn('month', F.to_date('month'))
    frame = frame.withColumn('push_events', F.col('publication_count')).withColumn('unique_articles', F.col('publication_count'))
    bounds = fit_bounds(frame, '2025-01-01', '2025-02-01')
    assert bounds['R']['p5_log'] == pytest.approx(.15)
    assert bounds['R']['p95_log'] == pytest.approx(2.85)
    assert bounds['R']['reference_non_null_rows'] == 4  # future March is excluded
    scored = apply_bounds(frame, bounds)
    values = {(r.technology_id,str(r.month)):r.R for r in scored.collect()}
    assert values['A','2025-01-01'] == 0 and values['B','2025-03-01'] == 100
    assert values['A','2025-02-01'] == pytest.approx(100*(1-.15)/(2.85-.15))


def test_unknown_scores_stay_null_and_formulas_use_equal_weights(spark):
    frame = spark.createDataFrame([('A', '2025-01-01', 0, None, 3), ('B', '2025-01-01', 3, 1, 0)],
        'technology_id string,month string,publication_count long,push_events long,unique_articles long')
    bounds = {c:{'metric':m,'p5_log':0.,'p95_log':math.log(4)} for c,m in
              [('R','publication_count'),('D','push_events'),('M','unique_articles')]}
    rows = add_hype_gap(add_tmi(apply_bounds(frame,bounds))).orderBy('technology_id').collect()
    assert rows[0].R == 0 and rows[0].D is None and rows[0].M == 100
    assert rows[0].TMI is None and rows[0].Hype_Gap is None
    assert rows[1].TMI == pytest.approx(50) and rows[1].Hype_Gap == pytest.approx(-75)


def test_degenerate_bounds_are_rejected(spark):
    frame = spark.createDataFrame([(0,0,0)], 'publication_count long,push_events long,unique_articles long').withColumn('month',F.lit('2025-01-01').cast('date'))
    with pytest.raises(ValueError,match='degenerate'):
        fit_bounds(frame,'2025-01-01','2025-01-01')


def test_three_month_change_uses_calendar_endpoints_not_previous_three_rows(spark):
    rows = [('A','2025-01-01',10.), ('A','2025-02-01',None),
            ('A','2025-04-01',25.), ('A','2025-05-01',30.), ('A','2025-06-01',35.)]
    df = spark.createDataFrame(rows,'technology_id string,month string,TMI double').withColumn('month',F.to_date('month'))
    result = {str(r.month):r for r in add_three_month_change(df).collect()}
    assert result['2025-04-01'].TMI_Change_3M == 15  # March is absent; January remains correct
    assert result['2025-05-01'].TMI_Change_3M is None  # February exists but is unknown
    assert result['2025-06-01'].TMI_Change_3M is None  # missing March is not imputed


def test_ranking_threshold_exclusions_and_deterministic_ties(spark):
    data = [('A',30.,5.), ('B',40.,5.), ('C',29.9,100.), ('D',80.,None), ('E',None,20.)]
    df = spark.createDataFrame(data,'technology_id string,TMI double,TMI_Change_3M double')
    for name,value in [('canonical_name','name'),('month','2025-01-01')]:df=df.withColumn(name,F.lit(value))
    for name in ['R','D','M','Hype_Gap']:df=df.withColumn(name,F.lit(0.))
    ranked,audit=rank_emerging(df,'2025-01-01')
    assert [(r.technology_id,r['rank']) for r in ranked.collect()]==[('A',1),('B',2)]
    assert {r.technology_id:r.ranking_status for r in audit.collect()}=={
        'A':'eligible','B':'eligible','C':'below_minimum_TMI','D':'unknown_three_month_change','E':'unknown_current_TMI'}


def test_known_lead_direction_missing_months_and_constant_series(spark):
    leading=[1.,7.,2.,9.,4.,0.,8.,3.,6.,5.,11.,2.]
    rows=[]
    for i,x in enumerate(leading):
        # D(t+2)=R(t) by construction. Drop one date to exercise calendar pairing.
        if i==5:continue
        rows.append(('A',f'2025-{i+1:02}-01',x,leading[i-2] if i>=2 else 20.+i,0.))
    df=spark.createDataFrame(rows,'technology_id string,month string,R double,D double,M double').withColumn('month',F.to_date('month'))
    curves,best=analyze(df,maximum_lag=3,minimum_pairs=5)
    summary={r.pair:r for r in best.collect()}
    assert summary['research_to_developer'].best_lag_months==2
    assert summary['research_to_developer'].best_correlation==pytest.approx(1.)
    assert summary['research_to_developer'].best_n_pairs==8
    assert summary['research_to_media'].best_lag_months is None
    assert summary['research_to_media'].status=='no_valid_lag'
    assert {r.status for r in curves.filter("pair='research_to_media'").collect()}=={'constant_series'}


def test_parquet_roundtrip_retains_dates_counts_and_nulls(spark,tmp_path):
    df=spark.createDataFrame([('A',date(2025,1,1),None,False),('B',date(2025,1,1),0,True)],
                            'technology_id string,month date,push_events long,all_sources_complete boolean')
    report=write_verified_parquet(df,tmp_path/'features')
    assert report['round_trip_verified'] and report['rows']==2 and report['files']
    restored=spark.read.parquet(str(tmp_path/'features')).orderBy('technology_id').collect()
    assert restored[0].push_events is None and restored[1].push_events==0
    assert restored[0].month==date(2025,1,1)


def test_checkpoint_reader_preserves_embedded_quotes_and_newlines(spark,tmp_path):
    from signalfusion.io import write_csv
    from signalfusion.transform.persist_features import read_csv_checkpoint
    path=tmp_path/'articles.csv'
    title='"Forced to issue guidelines": first line\nsecond line, with comma'
    write_csv(path,[{'title':title,'counted':'false','raw_rows':1}],['title','counted','raw_rows'])
    row=read_csv_checkpoint(spark,path).first()
    assert row.title==title and row.counted=='false' and row.raw_rows=='1'
