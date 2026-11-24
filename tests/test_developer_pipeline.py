import gzip
import json
from datetime import datetime

import pytest

from signalfusion.config import load_config, months
from signalfusion.ingest.gharchive import expected_hours, hour_name, validate_coverage
from signalfusion.ingest.github_repos import build_reviewed_map
from signalfusion.io import sha256, write_csv, write_json
from signalfusion.matching.github import contains, load_aliases, match_repository


def test_token_boundaries_and_unicode():
    assert contains("Topological-data analysis toolkit", "topological data analysis")
    assert contains("ＥＸＰＬＡＩＮＡＢＬＥ AI", "explainable ai")
    assert not contains("storage management", "rag")
    assert not contains("topic modeling", "")


def test_ambiguous_context_and_topic_boundaries():
    aliases = [{"technology_id": "X", "canonical_name": "Example", "alias": "agent", "context_terms": "simulation;negotiation"}]
    assert match_repository({"name": "agent-tool", "description": "marketing"}, aliases)[0]["match_status"] == "ambiguous"
    assert match_repository({"name": "agent-tool", "description": "simulation"}, aliases)[0]["match_status"] == "candidate"
    aliases[0]["alias"] = "topic modeling"
    assert not match_repository({"topics": ["topic", "modeling"]}, aliases)


def test_pending_aliases_cannot_enter_production(tmp_path):
    file = tmp_path / "aliases.csv"
    write_csv(file, [{"technology_id": "X", "canonical_name": "Example", "alias": "example", "source_scope": "github", "approved": "pending"}],
              ["technology_id", "canonical_name", "alias", "source_scope", "approved"])
    with pytest.raises(ValueError, match="No approved"):
        load_aliases(file)
    assert len(load_aliases(file, proposed=True)) == 1


def test_month_calendar_and_hour_names():
    assert list(months("2024-11-01", "2026-10-01"))[-1] == "2026-10-01"
    assert len(list(months("2024-11-01", "2026-10-01"))) == 24
    hours = list(expected_hours("2024-02-28", "2024-03-01"))
    assert len(hours) == 48
    assert hour_name(hours[0]) == "2024-02-28-0.json.gz"


def test_coverage_missing_hour_and_tampering(tmp_path):
    file = tmp_path / "2024-11-01-0.json.gz"
    with gzip.open(file, "wt") as stream:
        stream.write('{}\n')
    manifest = tmp_path / "coverage.json"
    write_json(manifest, {"hours": [{"hour": "2024-11-01T00:00:00+00:00", "path": str(file), "status": "complete", "sha256": sha256(file)}]})
    assert validate_coverage([manifest], "2024-11-01", "2024-11-01T01:00:00") == [str(file)]
    with pytest.raises(ValueError, match="Missing 1"):
        validate_coverage([manifest], "2024-11-01", "2024-11-01T02:00:00")
    file.write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed"):
        validate_coverage([manifest], "2024-11-01", "2024-11-01T01:00:00")


def test_current_config_is_valid():
    config = load_config("config/developer.yml")
    assert len(list(months(config["start_month"], config["end_month"]))) == 24


def test_reviewed_mapping_requires_approved_alias_and_reviewer(tmp_path):
    from signalfusion.ingest.github_repos import CANDIDATE_COLUMNS
    alias_file = tmp_path / "aliases.csv"
    write_csv(alias_file, [{"technology_id": "X", "canonical_name": "Example", "alias": "example", "source_scope": "github", "approved": "yes"}],
              ["technology_id", "canonical_name", "alias", "source_scope", "approved"])
    candidates = tmp_path / "candidates.csv"
    write_csv(candidates, [{"repo_id": "10", "technology_id": "X", "matched_alias": "example", "match_status": "candidate", "full_name": "owner/example"}], CANDIDATE_COLUMNS)
    review_file = tmp_path / "reviews.csv"
    columns = ["repo_id", "technology_id", "decision", "reviewed_by", "reviewed_at", "review_notes"]
    config = {"dictionary": alias_file, "repository_reviews": review_file, "paths": {"outputs": tmp_path / "out"}}
    review = {"repo_id": "10", "technology_id": "X", "decision": "approved", "reviewed_by": "", "reviewed_at": ""}
    write_csv(review_file, [review], columns)
    with pytest.raises(ValueError, match="reviewer"):
        build_reviewed_map(config, candidates)
    review.update(reviewed_by="Fixture Reviewer", reviewed_at="2026-11-24T12:00:00Z")
    write_csv(review_file, [review], columns)
    output = build_reviewed_map(config, candidates)
    assert (output / "github_repo_map.csv").exists()


def test_discovery_preserves_metadata_coverage_and_unmatched(tmp_path, monkeypatch):
    from signalfusion.ingest.github_repos import discover
    from signalfusion.io import read_csv
    file = tmp_path / "aliases.csv"
    write_csv(file, [{"technology_id": "X", "canonical_name": "Example", "alias": "topic modeling", "source_scope": "github", "approved": "yes"}],
              ["technology_id", "canonical_name", "alias", "source_scope", "approved"])
    class Response:
        status_code = 200
        def raise_for_status(self):
            pass
        def json(self):
            return {"total_count": 2000, "incomplete_results": True, "items": [
                {"id": 1, "name": "topic-modeling", "full_name": "owner/topic-modeling", "html_url": "https://github.com/owner/topic-modeling", "created_at": "2020-01-01T00:00:00Z"},
                {"id": 2, "name": "unrelated", "full_name": "owner/unrelated", "html_url": "https://github.com/owner/unrelated", "created_at": "2020-01-01T00:00:00Z"}]}
    monkeypatch.setattr("requests.Session.get", lambda *args, **kwargs: Response())
    config = {"dictionary": file, "paths": {"github_raw": tmp_path / "raw", "outputs": tmp_path / "out"},
              "github": {"per_page": 2, "max_pages": 1, "include_forks": False, "request_interval_seconds": 0}}
    output = discover(config, "fixture")
    candidates = read_csv(output / "repository_candidates.csv")
    assert len(candidates) == 1
    assert candidates[0]["review_status"] == "pending"
    assert candidates[0]["repo_id"] == "1"
    assert len(read_csv(output / "unmatched_repositories.csv")) == 1
    coverage = json.loads((output / "search_coverage.json").read_text())[0]
    assert coverage["truncated"] is True and coverage["incomplete_results"] is True
    assert json.loads(open(candidates[0]["source_file"]).read())["response"]["total_count"] == 2000
    monkeypatch.setattr("requests.Session.get", lambda *args, **kwargs: pytest.fail("Resume should use saved pages"))
    discover(config, "fixture", resume=True)
    assert len(read_csv(output / "repository_candidates.csv")) == 1


def test_complete_synthetic_month_end_to_end(spark, tmp_path):
    """Exercise real gzip ingestion, coverage checks, joins, Parquet, CSV and audit.

    Synthetic fixtures live only in pytest's temporary directory.
    """
    from signalfusion.io import read_csv
    from signalfusion.transform.developer_monthly import run
    config = {"start_month": "2025-02-01", "end_month": "2025-02-01", "dictionary": tmp_path / "dict.csv",
              "paths": {key: tmp_path / key for key in ["outputs", "repo_map", "events", "monthly"]}}
    write_csv(config["dictionary"], [{"technology_id": "FIXTURE", "canonical_name": "Fixture", "alias": "fixture", "source_scope": "github", "approved": "yes"}],
              ["technology_id", "canonical_name", "alias", "source_scope", "approved"])
    map_file = tmp_path / "map.csv"
    write_csv(map_file, [{"repo_id": "10", "technology_id": "FIXTURE", "reviewed_by": "Fixture Reviewer", "reviewed_at": "2026-11-24T00:00:00Z"}],
              ["repo_id", "technology_id", "reviewed_by", "reviewed_at"])
    entries = []
    archive = tmp_path / "archive"
    archive.mkdir()
    for index, hour in enumerate(expected_hours("2025-02-01", "2025-03-01")):
        file = archive / hour_name(hour)
        with gzip.open(file, "wt") as stream:
            if index == 0:
                event = {"id": "fixture-event", "type": "PushEvent", "repo": {"id": 10, "name": "fixture/test"},
                         "actor": {"id": 1}, "created_at": "2025-02-01T00:00:00Z"}
                stream.write(json.dumps(event) + "\n" + json.dumps(event) + "\n")
        entries.append({"hour": hour.isoformat(), "path": str(file), "sha256": sha256(file), "status": "complete"})
    manifest = tmp_path / "coverage.json"
    write_json(manifest, {"hours": entries})
    result = run(spark, config, map_file, [manifest], "synthetic-test")
    rows = read_csv(result / "developer_monthly.csv")
    assert len(rows) == 1
    assert rows[0]["push_events"] == "1"
    assert rows[0]["active_repositories"] == "1"
    assert rows[0]["month"] == "2025-02-01"
    assert json.loads((result / "run.json").read_text())["archive_hours"] == 672
    gold = spark.read.parquet(str(config["paths"]["monthly"] / "synthetic-test"))
    assert gold.first().push_events == 1


@pytest.fixture(scope="module")
def spark():
    from signalfusion.spark import session
    instance = session({"spark": {"master": "local[2]", "shuffle_partitions": 2}})
    instance.sparkContext.setLogLevel("ERROR")
    yield instance
    instance.stop()


def test_monthly_aggregation_dedup_ids_mapping_and_zeroes(spark):
    from pyspark.sql import functions as F
    from signalfusion.transform.developer_monthly import aggregate_monthly
    # Same repo renamed, duplicate event, repeated actor, non-push event,
    # unknown repo, explicit multi-technology map, and a zero-activity month.
    rows = [
        ("a", "PushEvent", 10, 1, "2024-11-01T00:00:00Z"),
        ("a", "PushEvent", 10, 1, "2024-11-01T00:00:00Z"),
        ("b", "PushEvent", 10, 1, "2024-11-30T23:59:59Z"),
        ("c", "PushEvent", 20, 2, "2024-11-20T12:00:00Z"),
        ("d", "IssuesEvent", 30, 3, "2024-11-20T12:00:00Z"),
        ("e", "PushEvent", 99, 4, "2024-11-20T12:00:00Z"),
    ]
    events = spark.createDataFrame(rows, "id string, type string, repo_id long, actor_id long, created_at string").withColumn("timestamp", F.to_timestamp("created_at"))
    mapping = spark.createDataFrame([(10, "X"), (10, "X"), (20, "X"), (30, "X"), (20, "Y")], "repo_id long, technology_id string")
    calendar = spark.createDataFrame([(t, m) for t in ["X", "Y", "Z"] for m in ["2024-11-01", "2024-12-01"]], "technology_id string, month string").withColumn("month", F.to_date("month"))
    monthly, matched = aggregate_monthly(events, mapping, calendar)
    results = {(r.technology_id, str(r.month)): r.asDict() for r in monthly.collect()}
    assert len(results) == 6
    november = results[("X", "2024-11-01")]
    assert (november["push_events"], november["active_repositories"], november["unique_developers"], november["issue_events"]) == (3, 2, 2, 1)
    assert results[("Y", "2024-11-01")]["push_events"] == 1
    assert results[("Z", "2024-11-01")]["push_events"] == 0
    assert results[("X", "2024-12-01")]["push_events"] == 0
    assert matched.count() == 5


def test_invalid_events_and_utc_date_boundaries(spark, tmp_path):
    from pyspark.sql import functions as F
    from signalfusion.transform.developer_monthly import EVENT_SCHEMA, prepare_events
    file = tmp_path / "events.json"
    data = [
        {"id": "1", "repo": {"id": 1}, "type": "PushEvent", "created_at": "2024-11-01T00:00:00Z"},
        {"id": "2", "repo": {"id": 1}, "type": "PushEvent", "created_at": "2024-12-01T00:00:00Z"},
        {"id": "3", "repo": {"id": 1}, "type": "PushEvent", "created_at": "2024-10-31T23:59:59Z"},
        {"id": "4", "repo": {}, "type": "PushEvent", "created_at": "2024-11-01T00:00:00Z"},
    ]
    file.write_text("\n".join(json.dumps(r) for r in data) + '\n{broken json\n')
    raw = spark.read.schema(EVENT_SCHEMA).json(str(file)).withColumn("source_file", F.input_file_name()).cache()
    raw.count()
    valid, invalid = prepare_events(raw, "2024-11-01", "2024-12-01")
    assert [r.id for r in valid.collect()] == ["1"]
    assert invalid.count() == 2
    raw.unpersist()


def test_mirror_rejects_partial_query_results(tmp_path, monkeypatch):
    from signalfusion.ingest.gharchive_mirror import query
    class Response:
        ok = True
        def json(self):
            return {"rows": 1, "data": [{"n": 10}], "exception": "query reached its limit"}
    monkeypatch.setattr("requests.get", lambda *args, **kwargs: Response())
    with pytest.raises(ValueError, match="partial"):
        query("SELECT count()", tmp_path / "not_accepted.json")
    assert not (tmp_path / "not_accepted.json").exists()


def test_mirror_replacement_aggregation_and_incomplete_month(spark):
    from pyspark.sql import functions as F
    from signalfusion.transform.mirror_developer_monthly import combine_repo_months, technology_months
    remote = [{"repo_id": "10", "month": "2025-05-01", "push_events": "2", "pull_request_events": "0", "fork_events": "0", "issue_events": "0", "watch_events": "0"}]
    patch = spark.createDataFrame([
        ("patch1", 10, "PushEvent", "2025-05-02T00:00:00Z"),
        ("patch1", 10, "PushEvent", "2025-05-02T00:00:00Z"),
        ("patch2", 20, "PushEvent", "2025-05-02T00:00:00Z"),
        ("patch3", 10, "PushEvent", "2025-06-01T00:00:00Z")],
        "id string,repo_id long,type string,created_at string").withColumn("timestamp", F.to_timestamp("created_at"))
    repo = combine_repo_months(spark, remote, patch)
    mapping = spark.createDataFrame([(10, "X"), (20, "X")], "repo_id long,technology_id string")
    coverage = [{"month": "2025-05-01", "coverage_status": "complete", "missing_archive_hours": 0},
                {"month": "2025-06-01", "coverage_status": "incomplete_source", "missing_archive_hours": 2}]
    monthly = technology_months(spark, repo, mapping, ["X", "Z"], ["2025-05-01", "2025-06-01"], coverage)
    result = {(r.technology_id,str(r.month)):r for r in monthly.collect()}
    assert result[("X","2025-05-01")].push_events == 4
    assert result[("X","2025-05-01")].active_repositories == 2
    assert result[("Z","2025-05-01")].push_events == 0
    assert result[("X","2025-06-01")].push_events is None
    assert result[("X","2025-06-01")].observed_push_events == 1
    assert result[("Z","2025-06-01")].push_events is None
    flagged = technology_months(spark, repo, mapping, ["X"], ["2025-05-01", "2025-06-01"], coverage,
                               [{"month": "2025-05-01", "type": "ForkEvent", "count": 3}])
    may = next(r for r in flagged.collect() if str(r.month) == "2025-05-01")
    assert may.push_events == 4
    assert may.fork_events is None
    assert may.observed_fork_events == 0
    assert "lack repository IDs" in may.optional_metric_warnings
    with pytest.raises(ValueError, match="Duplicate repository-month"):
        combine_repo_months(spark, remote + remote, patch)


def test_mirror_acquisition_and_export_without_gap_files(spark, tmp_path, monkeypatch):
    from signalfusion.ingest.gharchive_mirror import acquire
    from signalfusion.transform.mirror_developer_monthly import run
    from signalfusion.io import read_csv
    config = {"start_month": "2025-02-01", "end_month": "2025-02-01", "dictionary": tmp_path / "aliases.csv",
              "paths": {name: tmp_path / name for name in ["archive_raw", "outputs", "repo_map", "events", "monthly"]}}
    write_csv(config["dictionary"], [{"technology_id": "FIXTURE", "canonical_name": "Fixture", "alias": "fixture", "source_scope": "github", "approved": "yes"}],
              ["technology_id", "canonical_name", "alias", "source_scope", "approved"])
    map_path = tmp_path / "map.csv"
    write_csv(map_path, [{"repo_id": "10", "technology_id": "FIXTURE", "reviewed_by": "Fixture reviewer", "reviewed_at": "2026-11-24T00:00:00Z"}],
              ["repo_id", "technology_id", "reviewed_by", "reviewed_at"])
    hours = [h.strftime("%Y-%m-%d %H:%M:%S") for h in expected_hours("2025-02-01", "2025-03-01")]
    def fake_query(sql, snapshot_path):
        data = [] if sql.startswith("SELECT repo_id") else [{"month": "2025-02-01", "archive_hours": hours}]
        write_json(snapshot_path, {"query": sql, "strict_overflow_checks": True, "response": {"data": data}})
        return data
    monkeypatch.setattr("signalfusion.ingest.gharchive_mirror.query", fake_query)
    directory = acquire(config, map_path, tmp_path / "snapshots")
    result = run(spark, config, map_path, directory, "no-gap-fixture")
    rows = read_csv(result / "developer_monthly.csv")
    assert len(rows) == 1 and rows[0]["push_events"] == "0"
    assert rows[0]["coverage_status"] == "complete"
    assert json.loads((result / "run.json").read_text())["original_gap_files"] == 0
