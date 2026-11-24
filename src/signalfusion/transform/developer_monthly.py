"""Stable-ID event filtering and monthly developer metrics with PySpark."""
from pathlib import Path

from pyspark.sql import functions as F, types as T

from signalfusion.config import months
from signalfusion.ingest.gharchive import validate_coverage
from signalfusion.io import read_csv, sha256, write_csv, write_json
from signalfusion.matching.github import load_aliases

EVENT_SCHEMA = T.StructType([
    T.StructField("id", T.StringType()), T.StructField("type", T.StringType()),
    T.StructField("created_at", T.StringType()),
    T.StructField("repo", T.StructType([T.StructField("id", T.LongType()), T.StructField("name", T.StringType())])),
    T.StructField("actor", T.StructType([T.StructField("id", T.LongType())])),
    T.StructField("_corrupt_record", T.StringType()),
])


def prepare_events(raw, start, end_exclusive):
    frame = raw.select("id", "type", "created_at", F.col("repo.id").alias("repo_id"),
                       F.col("repo.name").alias("repo_name"), F.col("actor.id").alias("actor_id"),
                       "_corrupt_record", "source_file")
    frame = frame.withColumn("timestamp", F.to_timestamp("created_at", "yyyy-MM-dd'T'HH:mm:ss'Z'"))
    invalid = frame.filter(F.col("_corrupt_record").isNotNull() | F.col("id").isNull() |
                           (F.length("id") == 0) | F.col("repo_id").isNull() |
                           (F.col("repo_id") <= 0) | F.col("type").isNull() |
                           F.col("timestamp").isNull())
    valid = frame.filter(F.col("_corrupt_record").isNull() & F.col("id").isNotNull() &
                         (F.length("id") > 0) & F.col("repo_id").isNotNull() &
                         (F.col("repo_id") > 0) & F.col("type").isNotNull() &
                         F.col("timestamp").isNotNull())
    valid = valid.filter((F.col("timestamp") >= F.lit(start).cast("timestamp")) &
                         (F.col("timestamp") < F.lit(end_exclusive).cast("timestamp")))
    return valid, invalid


def aggregate_monthly(events, mapping, calendar):
    """One event per ID; one mapping per repo/technology; full technology calendar.

    Active repositories and unique developers count PushEvent participants.
    A repository explicitly mapped to two technologies contributes once to each.
    """
    mapping = mapping.select("repo_id", "technology_id").dropDuplicates()
    events = events.dropDuplicates(["id"])
    matched = events.join(F.broadcast(mapping), "repo_id", "inner")
    matched = matched.withColumn("month", F.to_date(F.date_trunc("month", "timestamp")))
    push = F.col("type") == "PushEvent"
    metrics = matched.groupBy("technology_id", "month").agg(
        F.sum(F.when(push, 1).otherwise(0)).cast("long").alias("push_events"),
        F.countDistinct(F.when(push, F.col("repo_id"))).alias("active_repositories"),
        F.countDistinct(F.when(push, F.col("actor_id"))).alias("unique_developers"),
        *[F.sum(F.when(F.col("type") == event, 1).otherwise(0)).cast("long").alias(name)
          for event, name in [("PullRequestEvent", "pull_request_events"), ("ForkEvent", "fork_events"),
                              ("IssuesEvent", "issue_events"), ("WatchEvent", "watch_events")]])
    result = calendar.join(metrics, ["technology_id", "month"], "left").fillna(0)
    return result.orderBy("technology_id", "month"), matched


def run(spark, config, map_csv, manifests, output_name):
    if not output_name or Path(output_name).name != output_name:
        raise ValueError("output_name must be a single directory name")
    aliases = load_aliases(config["dictionary"])
    technologies = sorted({a["technology_id"] for a in aliases})
    month_list = list(months(config["start_month"], config["end_month"]))
    from datetime import date
    last = date.fromisoformat(month_list[-1])
    end = date(last.year + (last.month == 12), last.month % 12 + 1, 1).isoformat()
    files = validate_coverage(manifests, month_list[0], end)
    reviews = read_csv(map_csv)
    keys = set()
    for row in reviews:
        key = (int(row["repo_id"]), row["technology_id"])
        if key in keys or key[0] <= 0 or key[1] not in technologies or not row["reviewed_by"] or not row["reviewed_at"]:
            raise ValueError("Invalid, unreviewed, or duplicate mapping")
        keys.add(key)
    if not keys:
        raise ValueError("Empty repository map")
    missing_technologies = set(technologies) - {tech for _, tech in keys}
    if missing_technologies:
        raise ValueError(f"No reviewed repositories for technologies: {sorted(missing_technologies)}")
    output = config["paths"]["outputs"] / output_name
    output.mkdir(parents=True, exist_ok=False)
    mapping = spark.createDataFrame(sorted(keys), "repo_id long, technology_id string")
    raw = (spark.read.schema(EVENT_SCHEMA).option("mode", "PERMISSIVE").json(files)
           .withColumn("source_file", F.input_file_name()).cache())
    raw.count()  # materialize corrupt-record column before filtering
    events, invalid = prepare_events(raw, month_list[0], end)
    invalid_count = invalid.count()
    if invalid_count:
        invalid.write.mode("error").parquet(str(output / "invalid_events"))
        raise ValueError(f"{invalid_count} malformed events; saved audit, no monthly output published")
    # Reject conflicting duplicate IDs; do not choose arbitrary payloads.
    conflicts = (events.select("id", "type", "created_at", "repo_id", "actor_id").distinct()
                 .groupBy("id").count().filter("count > 1"))
    if conflicts.limit(1).count():
        conflicts.write.parquet(str(output / "conflicting_event_ids"))
        raise ValueError("Conflicting duplicate event IDs; no monthly output published")
    calendar = spark.createDataFrame([(tech, month) for tech in technologies for month in month_list],
                                    "technology_id string, month string").withColumn("month", F.to_date("month"))
    monthly, matched = aggregate_monthly(events, mapping, calendar)
    monthly = monthly.cache()
    monthly.count()
    repo_path = config["paths"]["repo_map"] / output_name
    event_path = config["paths"]["events"] / output_name
    monthly_path = config["paths"]["monthly"] / output_name
    # Preserve the full reviewed map as provenance, not only its join keys.
    spark.read.option("header", True).csv(str(map_csv)).write.mode("error").parquet(str(repo_path))
    matched.write.mode("error").partitionBy("month").parquet(str(event_path))
    monthly.write.mode("error").partitionBy("month").parquet(str(monthly_path))
    rows = [row.asDict() for row in monthly.collect()]
    write_csv(output / "developer_monthly.csv", rows, monthly.columns)
    unique_events = events.dropDuplicates(["id"])
    unmatched = unique_events.join(mapping.select("repo_id").distinct(), "repo_id", "left_anti")
    unmatched.groupBy("source_file", "type").count().write.option("header", True).csv(str(output / "unmatched_event_counts"))
    write_json(output / "run.json", {"start_month": month_list[0], "end_month": month_list[-1],
        "archive_hours": len(files), "coverage_complete": True, "map_sha256": sha256(map_csv),
        "dictionary_sha256": sha256(config["dictionary"]),
        "coverage_manifests": [{"path": str(Path(p).resolve()), "sha256": sha256(p)} for p in manifests],
        "raw_events": raw.count(), "deduplicated_in_window_events": unique_events.count(),
        "matched_technology_events": matched.count(), "unmatched_events": unmatched.count(),
        "monthly_rows": len(rows), "historical_labels": False,
        "limitation": "Retrospective cohort selected using current repository metadata; not point-in-time discovery."})
    raw.unpersist()
    monthly.unpersist()
    return output
