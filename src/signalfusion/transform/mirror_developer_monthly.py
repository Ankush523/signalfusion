"""Combine mirror aggregates and original gap-hour records using PySpark.

Incomplete source months retain observed lower bounds but their final primary
metrics are null. They cannot silently enter scoring as complete observations.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

from pyspark.sql import functions as F, types as T

from signalfusion.config import months
from signalfusion.ingest.gharchive import expected_hours
from signalfusion.io import read_csv, sha256, write_csv, write_json
from signalfusion.transform.developer_monthly import EVENT_SCHEMA, prepare_events

METRICS = ["push_events", "pull_request_events", "fork_events", "issue_events", "watch_events"]
EVENT_METRICS = dict(zip(["PushEvent", "PullRequestEvent", "ForkEvent", "IssuesEvent", "WatchEvent"], METRICS))


def coverage_rows(config, directory):
    month_list = list(months(config["start_month"], config["end_month"]))
    last = datetime.fromisoformat(month_list[-1])
    end = last.replace(year=last.year + (last.month == 12), month=last.month % 12 + 1).date().isoformat()
    expected = {hour.isoformat() for hour in expected_hours(month_list[0], end)}
    witnessed = set()
    for name in ["public_hour_coverage", "additional_hour_coverage", "fork_gap_coverage"]:
        snapshot = json.loads((directory / (name + ".json")).read_text())
        if not snapshot.get("strict_overflow_checks"):
            raise ValueError("Coverage query did not enforce strict result limits")
        for row in snapshot["response"]["data"]:
            witnessed.update(datetime.fromisoformat(h).replace(tzinfo=timezone.utc).isoformat() for h in row["archive_hours"])
    downloads = json.loads((directory / "gap_downloads.json").read_text())
    files = []
    for record in downloads:
        if record["download_status"] != "complete":
            continue
        manifest = json.loads(Path(record["coverage_manifest"]).read_text())
        entries = manifest["hours"]
        if len(entries) != 1 or entries[0]["hour"] != record["hour"]:
            raise ValueError("Gap download manifest has incorrect hour")
        entry = entries[0]
        if entry["status"] != "complete" or sha256(entry["path"]) != entry["sha256"]:
            raise ValueError("Gap source file missing or changed")
        witnessed.add(entry["hour"])
        files.append(entry["path"])
    missing = expected - witnessed
    rows = []
    for month in month_list:
        prefix = month[:7]
        wanted = {h for h in expected if h.startswith(prefix)}
        absent = sorted(wanted & missing)
        rows.append({"month": month, "expected_archive_hours": len(wanted),
                     "available_archive_hours": len(wanted) - len(absent),
                     "missing_archive_hours": len(absent), "missing_hours_utc": ";".join(absent),
                     "coverage_status": "complete" if not absent else "incomplete_source"})
    return rows, sorted(files), end


def combine_repo_months(spark, remote_rows, patch_events):
    """Sum disjoint source-hour contributions, never sum distinct repo counts."""
    schema = T.StructType([T.StructField("repo_id", T.LongType(), False), T.StructField("month", T.StringType(), False)] +
                          [T.StructField(name, T.LongType(), False) for name in METRICS])
    keys = [(int(row["repo_id"]), row["month"]) for row in remote_rows]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate repository-month mirror aggregates")
    values = [(int(row["repo_id"]), row["month"], *[int(row[name]) for name in METRICS]) for row in remote_rows]
    if any(value < 0 for row in values for value in row[2:]):
        raise ValueError("Negative event count in mirror aggregates")
    remote = spark.createDataFrame(values, schema).withColumn("month", F.to_date("month"))
    patch = patch_events.dropDuplicates(["id"]).withColumn("month", F.to_date(F.date_trunc("month", "timestamp")))
    patch_counts = patch.groupBy("repo_id", "month").agg(*[
        F.sum(F.when(F.col("type") == event, 1).otherwise(0)).cast("long").alias(metric)
        for event, metric in EVENT_METRICS.items()])
    return remote.unionByName(patch_counts).groupBy("repo_id", "month").agg(*[F.sum(name).alias(name) for name in METRICS])


def technology_months(spark, repo_months, mapping, technologies, month_list, coverage, unattributable=None):
    frame = repo_months.join(F.broadcast(mapping.select("repo_id", "technology_id").dropDuplicates()), "repo_id")
    grouped = frame.groupBy("technology_id", "month").agg(
        *[F.sum(name).cast("long").alias(name) for name in METRICS],
        F.countDistinct(F.when(F.col("push_events") > 0, F.col("repo_id"))).alias("active_repositories"))
    calendar = spark.createDataFrame([(t, m) for t in technologies for m in month_list], "technology_id string, month string").withColumn("month", F.to_date("month"))
    monthly = calendar.join(grouped, ["technology_id", "month"], "left").fillna(0)
    quality = spark.createDataFrame([(row["month"], row["coverage_status"], row["missing_archive_hours"]) for row in coverage],
                                    "month string, coverage_status string, missing_archive_hours long").withColumn("month", F.to_date("month"))
    monthly = monthly.join(quality, "month")
    for name in ["push_events", "active_repositories", *METRICS[1:]]:
        monthly = monthly.withColumn("observed_" + name, F.col(name))
        monthly = monthly.withColumn(name, F.when(F.col("coverage_status") == "complete", F.col(name)).otherwise(F.lit(None).cast("long")))
    monthly = monthly.withColumn("optional_metric_warnings", F.lit(""))
    for record in unattributable or []:
        metric = EVENT_METRICS.get(record["type"])
        if metric and metric != "push_events":
            affected = F.col("month") == F.lit(record["month"]).cast("date")
            monthly = monthly.withColumn(metric, F.when(affected, F.lit(None).cast("long")).otherwise(F.col(metric)))
            warning = f"{metric}: {record['count']} source records lack repository IDs; observed count is a lower bound. "
            monthly = monthly.withColumn("optional_metric_warnings", F.when(affected, F.concat("optional_metric_warnings", F.lit(warning))).otherwise(F.col("optional_metric_warnings")))
    columns = ["technology_id", "month", "push_events", "active_repositories", *METRICS[1:],
               "coverage_status", "missing_archive_hours", "observed_push_events", "observed_active_repositories",
               *["observed_" + name for name in METRICS[1:]], "optional_metric_warnings"]
    return monthly.select(*columns).orderBy("technology_id", "month")


def run(spark, config, map_path, mirror_directory, run_name):
    directory = Path(mirror_directory)
    if Path(run_name).name != run_name:
        raise ValueError("run_name must be a directory name")
    output = config["paths"]["outputs"] / run_name
    output.mkdir(parents=True, exist_ok=False)
    coverage, files, end = coverage_rows(config, directory)
    reviews = read_csv(map_path)
    pairs = [(int(row["repo_id"]), row["technology_id"]) for row in reviews]
    if len(set(pairs)) != len(pairs) or any(not r["reviewed_by"] or not r["reviewed_at"] for r in reviews):
        raise ValueError("Repository map must contain unique reviewed pairs")
    technologies = sorted({row["technology_id"] for row in reviews})
    from signalfusion.matching.github import load_aliases
    authorized = {row["technology_id"] for row in load_aliases(config["dictionary"])}
    if set(technologies) != authorized or any(repo <= 0 for repo, _ in pairs):
        raise ValueError("Repository map must cover exactly the approved technology scope with positive IDs")
    raw = (spark.read.schema(EVENT_SCHEMA).json(files).withColumn("source_file", F.input_file_name()) if files
           else spark.createDataFrame([], EVENT_SCHEMA).withColumn("source_file", F.lit(None).cast("string"))).cache()
    raw_count = raw.count()
    events, invalid = prepare_events(raw, config["start_month"], end)
    unattributable = []
    if invalid.limit(1).count():
        invalid.write.parquet(str(output / "invalid_events"))
        # Unattributable non-PushEvents do not change primary developer metrics.
        # Preserve them and null the affected optional metric for that month.
        unsafe = invalid.filter(F.col("_corrupt_record").isNotNull() | F.col("id").isNull() |
                                (F.length("id") == 0) | F.col("timestamp").isNull() |
                                F.col("type").isNull() | (F.col("type") == "PushEvent") |
                                (F.col("repo_id").isNotNull() & (F.col("repo_id") > 0)))
        if unsafe.limit(1).count():
            raise ValueError("Malformed or unattributable primary gap-hour events; inspect audit")
        unattributable = [row.asDict() for row in invalid.withColumn("month", F.date_format("timestamp", "yyyy-MM-01")).groupBy("month", "type").count().collect()]
        write_csv(output / "unattributable_event_counts.csv", unattributable, ["month", "type", "count"])
    events = events.filter(F.col("repo_id").isin([repo for repo, _ in pairs])).cache()
    conflicts = events.select("id", "repo_id", "created_at", "type", "actor_id").distinct().groupBy("id").count().filter("count > 1")
    if conflicts.limit(1).count():
        raise ValueError("Conflicting original event IDs in gap-hour data")
    snapshot = json.loads((directory / "repo_monthly_replaced_gaps.json").read_text())
    if not snapshot.get("strict_overflow_checks"):
        raise ValueError("Mirror query may have returned partial results")
    # The mirror query must explicitly exclude each replaced source hour.
    query = snapshot["query"]
    for entry in json.loads((directory / "gap_downloads.json").read_text()):
        if entry["download_status"] == "complete" and datetime.fromisoformat(entry["hour"]).strftime("%Y-%m-%d %H:%M:%S") not in query:
            raise ValueError("Mirror query does not exclude a replaced archive hour")
    repo_months = combine_repo_months(spark, snapshot["response"]["data"], events).cache()
    mapping = spark.createDataFrame(pairs, "repo_id long, technology_id string")
    monthly = technology_months(spark, repo_months, mapping, technologies,
                               list(months(config["start_month"], config["end_month"])), coverage, unattributable).cache()
    rows = [row.asDict() for row in monthly.collect()]
    if len(rows) != len(technologies) * len(coverage):
        raise ValueError("Monthly output does not match the complete technology calendar")
    spark.read.option("header", True).csv(str(map_path)).write.parquet(str(config["paths"]["repo_map"] / run_name))
    repo_months.write.partitionBy("month").parquet(str(config["paths"]["events"] / run_name / "repo_monthly"))
    events.write.partitionBy("type").parquet(str(config["paths"]["events"] / run_name / "original_gap_events"))
    monthly.write.partitionBy("month").parquet(str(config["paths"]["monthly"] / run_name))
    write_csv(output / "developer_monthly.csv", rows, monthly.columns)
    write_csv(output / "archive_coverage.csv", coverage, list(coverage[0]))
    write_csv(output / "github_repo_map.csv", reviews, list(reviews[0]))
    repo_rows = [row.asDict() for row in repo_months.orderBy("repo_id", "month").collect()]
    write_csv(output / "repository_monthly.csv", repo_rows, repo_months.columns)
    write_json(output / "run.json", {"source": "GH Archive via ClickHouse public mirror plus original archive gap files",
        "start_month": config["start_month"], "end_month": config["end_month"],
        "technologies": len(technologies), "repository_mappings": len(reviews), "monthly_rows": len(rows),
        "complete_months": sum(row["coverage_status"] == "complete" for row in coverage),
        "missing_source_hours": sum(row["missing_archive_hours"] for row in coverage),
        "original_gap_files": len(files), "original_gap_raw_events": raw_count,
        "original_gap_cohort_events": events.count(),
        "unattributable_optional_events": unattributable,
        "observed_push_events": sum(row["observed_push_events"] for row in rows),
        "map_sha256": sha256(map_path), "dictionary_sha256": sha256(config["dictionary"]),
        "source_snapshots": {str(p): sha256(p) for p in sorted(directory.glob("*.json"))},
        "historical_labels": False, "mirror_event_ids_available": False,
        "limitations": ["Retrospective assistant-reviewed fixed repository cohort; not exhaustive GitHub coverage.",
            "Public mirror does not retain original event IDs; its counts are ingested event rows, not independently ID-deduplicated.",
            "Original gap-hour events are deduplicated by event ID; replaced hours are excluded from mirror query.",
            "Incomplete source months have NULL primary metrics. observed_* fields retain lower bounds.",
            "Archive-hour witnesses establish presence, not absence of upstream capture or parser loss."]})
    raw.unpersist(); events.unpersist(); repo_months.unpersist(); monthly.unpersist()
    return output
