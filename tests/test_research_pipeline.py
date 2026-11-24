import json
from pathlib import Path

import pytest

from signalfusion.ingest.openalex import fetch_partition, save_page
from signalfusion.io import sha256, write_csv, write_json
from signalfusion.matching.openalex import match_work, reconstruct_abstract


def work(identifier, title="Cellular automata", day="2024-11-01", institutions=None):
    return {"id": f"https://openalex.org/W{identifier}", "display_name": title,
            "publication_date": day, "type": "article", "primary_topic": {"id": "https://openalex.org/T1"},
            "authorships": [{"institutions": [{"id": i} for i in (institutions or [])]}],
            "abstract_inverted_index": None, "is_authors_truncated": False}


class ClientFixture:
    def __init__(self, duplicate=False):
        self.calls = 0
        self.duplicate = duplicate
    def get(self, path, params):
        self.calls += 1
        rows = [work(1), work(2)] if params["page"] == 1 else [work(1 if self.duplicate else 3)]
        return {"meta": {"count": 3, "per_page": 2}, "results": rows}, {}


def test_complete_pagination_resume_and_duplicate_detection(tmp_path):
    config = {"openalex": {"types": ["article", "preprint"], "page_size": 2, "fallback_page_size": 1}}
    tech = {"technology_id": "X", "topic_id": "T1"}
    client = ClientFixture()
    result = fetch_partition(client, config, tech, "2024-11-01", tmp_path / "valid")
    assert result["publication_count"] == 3 and len(result["pages"]) == 2
    assert client.calls == 2
    result2 = fetch_partition(client, config, tech, "2024-11-01", tmp_path / "valid")
    assert result2 == result and client.calls == 2
    with pytest.raises(ValueError, match="Duplicate work ID"):
        fetch_partition(ClientFixture(duplicate=True), config, tech, "2024-11-01", tmp_path / "invalid")


def test_reconstruct_and_match_title_abstract():
    abstract, status = reconstruct_abstract({"learning": [3], "We": [0], "study": [1], "multimodal": [2]})
    assert abstract == "We study multimodal learning" and status == "available"
    aliases = [{"alias": "multimodal learning", "approved": "yes"}, {"alias": "study", "approved": "no"}]
    matches, fields = match_work("Methods", abstract, aliases)
    assert matches == ["multimodal learning"] and fields == ["abstract"]
    assert reconstruct_abstract(None) == ("", "missing")
    assert reconstruct_abstract({"a": [0], "b": [0]})[1] == "invalid_inverted_index"
    assert match_work("Storage", "", [{"alias": "rag", "approved": "yes"}])[0] == []


@pytest.fixture(scope="module")
def spark():
    from signalfusion.spark import session
    instance = session({"spark": {"master": "local[2]", "shuffle_partitions": 2}})
    instance.sparkContext.setLogLevel("ERROR")
    yield instance
    instance.stop()


def test_counts_deduplicate_works_and_institutions_without_explode_inflation(spark):
    from pyspark.sql import functions as F
    from signalfusion.transform.research_monthly import aggregate_monthly
    data = spark.createDataFrame([
        ("X", "W1", "2024-11-01", ["I1", "I2", "I1"]),
        ("X", "W1", "2024-11-01", ["I1", "I2", "I1"]),
        ("X", "W2", "2024-11-01", ["I2", "I3"]),
        ("X", "W3", "2024-12-01", [])],
        "technology_id string,work_id string,month string,institution_ids array<string>").withColumn("month", F.to_date("month"))
    calendar = spark.createDataFrame([(t,m) for t in ["X","Y"] for m in ["2024-11-01","2024-12-01"]],
                                     "technology_id string,month string").withColumn("month", F.to_date("month"))
    rows = {(r.technology_id,str(r.month)):r for r in aggregate_monthly(data,calendar).collect()}
    assert len(rows) == 4
    assert (rows[("X","2024-11-01")].publication_count, rows[("X","2024-11-01")].unique_institutions) == (2,3)
    assert (rows[("X","2024-12-01")].publication_count, rows[("X","2024-12-01")].unique_institutions) == (1,0)
    assert rows[("Y","2024-11-01")].publication_count == 0


def test_research_export_end_to_end_and_incomplete_acquisition_rejected(spark,tmp_path,monkeypatch):
    from signalfusion.ingest.openalex import SELECT
    from signalfusion.transform.research_monthly import run, prepare
    from signalfusion.io import read_csv
    config = {"start_month": "2024-11-01", "end_month": "2024-12-01", "technology_map": tmp_path / "topics.csv",
              "aliases": tmp_path / "aliases.csv", "developer_monthly": tmp_path / "developer.csv",
              "openalex": {"min_request_interval_seconds": 0},
              "paths": {name:tmp_path/name for name in ["interim","outputs","silver","gold"]}}
    write_csv(config["technology_map"],[{"technology_id":"X","topic_id":"T1"}],["technology_id","topic_id"])
    write_csv(config["aliases"],[{"technology_id":"X","alias":"cellular automata","approved":"yes"}], ["technology_id","alias","approved"])
    write_csv(config["developer_monthly"],[{"technology_id":"X","month":m} for m in ["2024-11-01","2024-12-01"]],["technology_id","month"])
    raw = tmp_path / "raw";raw.mkdir()
    source = raw / "nov.json.gz"
    data = [work(1,institutions=["https://openalex.org/I1"]),work(2,title="Unrelated topic title")]
    data[0]['is_authors_truncated']=True
    def full_authorships(client,path,params):
        assert path=='works/W1'
        return {'id':'https://openalex.org/W1','authorships':[{'institutions':[{'id':'https://openalex.org/I1'},{'id':'https://openalex.org/I2'}]}]},{}
    monkeypatch.setattr('signalfusion.ingest.openalex.Client.get',full_authorships)
    save_page(source,{"select":SELECT},{"results":data},{})
    december=raw / "dec.json.gz";save_page(december,{}, {"results":[]},{})
    manifest={"technology_map_sha256":sha256(config["technology_map"]),"failures":[],"complete_partitions":[
        {"technology_id":"X","topic_id":"T1","month":"2024-11-01","record_month_filter":"2024-11-01","publication_count":2,"pages":[{"path":str(source),"sha256":sha256(source)}]},
        {"technology_id":"X","topic_id":"T1","month":"2024-12-01","record_month_filter":"2024-12-01","publication_count":0,"pages":[{"path":str(source),"sha256":sha256(source)}]}]}
    write_json(raw/"acquisition.json",manifest)
    # Step 10 must build before Step 12 exists; cross-source checks are separate.
    config['developer_monthly'].unlink()
    output=run(spark,config,raw,"fixture")
    rows=read_csv(output/"research_monthly.csv")
    assert [r['publication_count'] for r in rows]==['1','0']
    assert rows[0]['unique_institutions']=='2'
    assert json.loads((output/'run.json').read_text())['resolved_truncated_authorships']==1
    assert len(read_csv(output/'unmatched_publications.csv'))==1
    assert read_csv(output/'research_topic_monthly.csv')[0]['publication_count']=='2'
    manifest['complete_partitions'].pop();write_json(raw/'acquisition.json',manifest)
    with pytest.raises(ValueError,match='incomplete'):
        prepare(config,raw,'incomplete')


def test_source_readiness_preserves_known_developer_gap_and_rejects_duplicate(tmp_path):
    from signalfusion.evaluation.source_readiness import assess
    research=tmp_path/'research.csv';developer=tmp_path/'developer.csv';technologies=tmp_path/'technologies.csv'
    write_csv(technologies,[{'technology_id':'X'}],['technology_id'])
    row={'technology_id':'X','month':'2025-06-01','publication_count':2,'unique_institutions':1}
    write_csv(research,[row],list(row))
    developer_row={'technology_id':'X','month':'2025-06-01','push_events':'','active_repositories':'','coverage_status':'incomplete_source'}
    write_csv(developer,[developer_row],list(developer_row))
    result=assess(research,developer,technologies,'2025-06-01','2025-06-01',tmp_path/'status.json')
    assert result['research_developer_calendars_match'] is True
    assert len(result['incomplete_developer_primary_rows'])==1
    write_csv(research,[row,row],list(row))
    with pytest.raises(ValueError,match='Duplicate'):
        assess(research,developer,technologies,'2025-06-01','2025-06-01',tmp_path/'status.json')
