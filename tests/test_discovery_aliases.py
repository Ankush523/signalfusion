import json
import shutil
from pathlib import Path

import pytest


@pytest.fixture(scope='module')
def spark():
    from signalfusion.spark import session
    spark=session({'spark':{'master':'local[2]','shuffle_partitions':2}})
    spark.sparkContext.setLogLevel('ERROR')
    yield spark
    spark.stop()


def test_exact_growth_volume_zero_baseline_and_global_ranking(spark):
    from signalfusion.discovery.rank_topics import rank
    values={'T1':[0,20,20,10,20,40,40,20], 'T2':[10,10,10,19,100,100,100,100],
            'T3':[50,0,0,0,50,0,0,100], 'T4':[25,25,0,0,30,30,0,40], 'T5':[10,10,10,20,15,15,30,60]}
    rows=[(t,t,'description','History' if t=='T5' else 'Computer Science','subfield',q,n) for t,counts in values.items() for q,n in enumerate(counts,1)]
    frame=spark.createDataFrame(rows,'topic_id string,topic_name string,description string,field string,subfield string,quarter int,papers long')
    config={'year1_min':50,'year2_min':100,'positive_yoy_quarters_min':3,'top_n':50}
    all_topics,eligible,top=rank(frame,config)
    result={r.topic_id:r for r in all_topics.collect()}
    assert result['T1'].positive_yoy_quarters==4
    assert result['T1'].growth_pct==pytest.approx(140.0)
    assert result['T4'].positive_yoy_quarters==3
    assert [r.topic_id for r in top.collect()]==['T1','T5','T4']
    assert eligible.count()==3


def test_frozen_dictionary_integrity_and_strict_scope(tmp_path):
    from signalfusion.matching.dictionary import verify_freeze
    lock=verify_freeze('config/dictionary_lock.json')
    assert lock['technology_count']==11
    assert lock['independent_human_review'] is False
    for name in lock['files']:
        shutil.copy2(Path('config')/name,tmp_path/name)
    shutil.copytree('config/dictionary_versions',tmp_path/'dictionary_versions')
    shutil.copy2('config/dictionary_lock.json',tmp_path/'dictionary_lock.json')
    assert verify_freeze(tmp_path/'dictionary_lock.json')['version']==lock['version']
    with (tmp_path/'research_aliases.csv').open('a') as f:f.write('\nchanged')
    with pytest.raises(ValueError,match='changed'):
        verify_freeze(tmp_path/'dictionary_lock.json')


def test_real_chroma_persistence_query_and_metadata_filter(tmp_path):
    import chromadb
    from chromadb.config import Settings
    client=chromadb.PersistentClient(path=str(tmp_path/'chroma'),settings=Settings(anonymized_telemetry=False))
    collection=client.create_collection(name='alias_test',embedding_function=None,configuration={'hnsw':{'space':'cosine'}})
    collection.add(ids=['exact','other'],embeddings=[[1.0,0.0],[0.0,1.0]],documents=['cellular automata','access control'],metadatas=[{'technology_id':'A'},{'technology_id':'B'}])
    result=collection.query(query_embeddings=[[1.0,0.0]],where={'technology_id':'A'},n_results=1)
    assert result['ids']==[['exact']]
    assert result['distances'][0][0]==pytest.approx(0.0,abs=1e-6)
    reopened=chromadb.PersistentClient(path=str(tmp_path/'chroma'),settings=Settings(anonymized_telemetry=False))
    assert reopened.get_collection('alias_test',embedding_function=None).count()==2
