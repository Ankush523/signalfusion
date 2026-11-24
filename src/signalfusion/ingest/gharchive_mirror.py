"""Read-only GH Archive mirror acquisition with strict query overflow handling.

ClickHouse is only a public acquisition endpoint. Silver/Gold remain local
Parquet and final technology aggregation runs in PySpark.
"""
from datetime import datetime, timezone
from pathlib import Path

import requests

from signalfusion.io import write_json

ENDPOINT = "https://sql-clickhouse.clickhouse.com/"


def query(sql, snapshot_path, endpoint=ENDPOINT):
    response = requests.get(endpoint, params={
        "user": "demo", "query": sql + " FORMAT JSON",
        "read_overflow_mode": "throw", "result_overflow_mode": "throw",
        "timeout_overflow_mode": "throw", "max_execution_time": 60,
        "max_rows_to_read": 1_000_000_000, "max_result_rows": 10000,
    }, timeout=(20, 90))
    if not response.ok:
        raise RuntimeError(f"Mirror HTTP {response.status_code}: {response.text[:1000]}")
    data = response.json()
    if data.get("exception") or data.get("rows_before_limit_at_least"):
        raise ValueError("Mirror returned partial results or an exception")
    if data.get("rows") != len(data.get("data", [])):
        raise ValueError("Mirror response row count mismatch")
    write_json(snapshot_path, {"endpoint": endpoint, "query": sql,
                             "observed_at": datetime.now(timezone.utc).isoformat(),
                             "response": data, "strict_overflow_checks": True})
    return data["data"]


def download_gaps(config, availability_path, manifest_path):
    """Acquire only mirror-gap hours available at the original archive."""
    import json
    from concurrent.futures import ThreadPoolExecutor
    from datetime import timedelta
    from signalfusion.ingest.gharchive import download
    availability = json.loads(Path(availability_path).read_text())
    def acquire(entry):
        if entry["status"] != 200:
            return {**entry, "download_status": "source_unavailable"}
        start = datetime.fromisoformat(entry["hour"])
        coverage = download(config, start.isoformat(), (start + timedelta(hours=1)).isoformat())
        return {**entry, "download_status": "complete", "coverage_manifest": str(coverage)}
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(acquire, availability))
    write_json(manifest_path, rows)
    return rows


def fetch_repo_monthly(map_path, excluded_hours, output_path, start="2024-11-01", end="2026-11-01"):
    """Fetch stable-ID aggregates, replacing specified hours with original JSON."""
    from signalfusion.io import read_csv
    # Parse/validate all interpolated values; SQL never includes unvalidated input.
    start = datetime.fromisoformat(start).date().isoformat()
    end = datetime.fromisoformat(end).date().isoformat()
    ids = sorted({int(row["repo_id"]) for row in read_csv(map_path)})
    if not ids or min(ids) <= 0:
        raise ValueError("Need positive stable repository IDs")
    values = ",".join(f"'{value}'" for value in ids)
    hour_values = ",".join("'" + datetime.fromisoformat(h).strftime("%Y-%m-%d %H:%M:%S") + "'" for h in excluded_hours)
    exclude = f" AND file_time NOT IN ({hour_values})" if hour_values else ""
    sql = ("SELECT repo_id,toStartOfMonth(created_at) AS month,"
           "countIf(event_type='PushEvent') AS push_events,"
           "countIf(event_type='PullRequestEvent') AS pull_request_events,"
           "countIf(event_type='ForkEvent') AS fork_events,"
           "countIf(event_type='IssuesEvent') AS issue_events,"
           "countIf(event_type='WatchEvent') AS watch_events "
           f"FROM github.github_events WHERE repo_id IN ({values}) "
           f"AND created_at>='{start}' AND created_at<'{end}'{exclude} "
           "AND event_type IN ('PushEvent','PullRequestEvent','ForkEvent','IssuesEvent','WatchEvent') "
           "GROUP BY repo_id,month ORDER BY repo_id,month")
    return query(sql, output_path)


def acquire(config, map_path, directory):
    """Reproduce the bounded mirror backfill and original-file gap repair."""
    import json
    from concurrent.futures import ThreadPoolExecutor
    from datetime import date
    from signalfusion.ingest.gharchive import expected_hours, hour_name
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    start = config["start_month"]
    last = date.fromisoformat(config["end_month"])
    end = date(last.year + (last.month == 12), last.month % 12 + 1, 1).isoformat()
    expected = {h.isoformat() for h in expected_hours(start, end)}
    witnessed = set()
    for name, types in [("public_hour_coverage", "'PublicEvent'"),
                        ("additional_hour_coverage", "'ReleaseEvent','GollumEvent','MemberEvent'")]:
        sql = ("SELECT toStartOfMonth(file_time) AS month,arraySort(groupUniqArray(file_time)) AS archive_hours,"
               f"count() AS witness_events FROM github.events WHERE event_type IN ({types}) "
               f"AND file_time>='{start}' AND file_time<'{end}' GROUP BY month ORDER BY month")
        rows = query(sql, directory / (name + ".json"))
        witnessed.update(datetime.fromisoformat(h).replace(tzinfo=timezone.utc).isoformat() for row in rows for h in row["archive_hours"])
    missing = sorted(expected - witnessed)
    values = ",".join("'" + datetime.fromisoformat(h).strftime("%Y-%m-%d %H:%M:%S") + "'" for h in missing)
    if values:
        sql = "SELECT arraySort(groupUniqArray(file_time)) AS archive_hours,count() AS witness_events FROM github.events WHERE event_type='ForkEvent' AND file_time IN (" + values + ")"
        rows = query(sql, directory / "fork_gap_coverage.json")
        witnessed.update(datetime.fromisoformat(h).replace(tzinfo=timezone.utc).isoformat() for row in rows for h in row["archive_hours"])
    else:
        write_json(directory / "fork_gap_coverage.json", {"strict_overflow_checks": True, "response": {"data": []}})
    missing = sorted(expected - witnessed)
    write_json(directory / "hour_coverage_union.json", {"expected_hours": len(expected), "witnessed_hours": len(expected) - len(missing), "missing_hours": missing})
    def availability(hour):
        url = "https://data.gharchive.org/" + hour_name(datetime.fromisoformat(hour))
        response = requests.head(url, timeout=30)
        if response.status_code not in (200, 404):
            response.raise_for_status()
        return {"hour": hour, "url": url, "status": response.status_code, "bytes": response.headers.get("Content-Length")}
    with ThreadPoolExecutor(max_workers=4) as pool:
        sources = list(pool.map(availability, missing))
    write_json(directory / "gap_source_availability.json", sources)
    downloads = download_gaps(config, directory / "gap_source_availability.json", directory / "gap_downloads.json")
    replaced = [row["hour"] for row in downloads if row["download_status"] == "complete"]
    fetch_repo_monthly(map_path, replaced, directory / "repo_monthly_replaced_gaps.json", start, end)
    return directory
