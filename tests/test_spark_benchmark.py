import json
from pyspark.sql import Row
from signalfusion.evaluation.spark_benchmark import event_metrics,result_digest


def test_result_digest_ignores_partition_order_but_preserves_counts():
    a=[Row(month='2025-01-01',events=3),Row(month='2025-02-01',events=1)]
    assert result_digest(a)==result_digest(a[::-1])
    assert result_digest(a)!=result_digest(a+[a[0]])


def test_event_metrics_attribute_only_the_requested_job(tmp_path):
    events=[dict(Event='SparkListenerJobStart',**{'Stage IDs':[2],'Properties':{'spark.jobGroup.id':'trial'}}),
      dict(Event='SparkListenerTaskEnd',**{'Stage ID':2,'Task Metrics':{'Input Metrics':{'Bytes Read':120},
        'Shuffle Read Metrics':{'Remote Bytes Read':2,'Local Bytes Read':3},'Shuffle Write Metrics':{'Shuffle Bytes Written':9}}}),
      dict(Event='SparkListenerTaskEnd',**{'Stage ID':8,'Task Metrics':{'Input Metrics':{'Bytes Read':999}}})]
    (tmp_path/'eventlog').write_text('\n'.join(json.dumps(e) for e in events))
    assert event_metrics(tmp_path)=={'trial':dict(stages=1,tasks=1,input_bytes=120,shuffle_read_bytes=5,shuffle_write_bytes=9)}
