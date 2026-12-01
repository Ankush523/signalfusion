"""Build monthly research tables from complete OpenAlex publication snapshots."""
import json
import re
from pathlib import Path

from pyspark.sql import functions as F, types as T

from signalfusion.config import months
from signalfusion.ingest.openalex import Client, SELECT, read_page, save_page
from signalfusion.io import read_csv, sha256, write_csv, write_json
from signalfusion.matching.openalex import match_work, reconstruct_abstract
from signalfusion.matching.research_rules import load_rules, classify

WORK_SCHEMA = T.StructType([
    *[T.StructField(name, T.StringType()) for name in ["work_id", "doi", "technology_id", "topic_id", "title", "publication_date", "month",
                                                     "abstract_status", "match_status", "source_file", "metadata_observed_at",
                                                     "abstract", "publication_type", "review_evidence"]],
    T.StructField("institution_ids", T.ArrayType(T.StringType())),
    T.StructField("matched_aliases", T.ArrayType(T.StringType())),
    T.StructField("matched_fields", T.ArrayType(T.StringType())),
    T.StructField("full_authorships_resolved", T.BooleanType()),
])


def prepare(config, acquisition_path, run_name):
    raw_directory = Path(acquisition_path)
    manifest = json.loads((raw_directory / "acquisition.json").read_text())
    technologies = read_csv(config["technology_map"])
    aliases = read_csv(config["aliases"])
    rules = load_rules(config['matching_rules']) if config.get('matching_rules') else None
    override_keys_seen = set()
    valid_techs = {row["technology_id"] for row in technologies}
    if valid_techs != {row["technology_id"] for row in aliases if row["approved"] == "yes"}:
        raise ValueError("Research aliases must cover exactly the mapped technology scope")
    if sha256(config["technology_map"]) != manifest["technology_map_sha256"]:
        raise ValueError("Topic mapping changed after acquisition")
    expected = {(t, m) for t in valid_techs for m in months(config["start_month"], config["end_month"])}
    partitions = manifest["complete_partitions"]
    actual = {(p["technology_id"], p["month"]) for p in partitions}
    if manifest["failures"] or actual != expected or len(partitions) != len(expected):
        raise ValueError("Research acquisition is incomplete; missing months cannot become zeroes")
    interim = config["paths"]["interim"] / run_name
    interim.mkdir(parents=True, exist_ok=False)
    file = interim / "publications.jsonl"
    client = Client(float(config["openalex"]["min_request_interval_seconds"]))
    identifiers = set()
    total, matched_count, resolved_count = 0, 0, 0
    alias_groups = {tech: [a for a in aliases if a["technology_id"] == tech] for tech in valid_techs}
    authorship_sources = []
    with file.open("w", encoding="utf-8") as stream:
        for partition in sorted(partitions, key=lambda p: (p["technology_id"], p["month"])):
            count = 0
            for page in partition["pages"]:
                source_file = Path(page["path"])
                if sha256(source_file) != page["sha256"]:
                    raise ValueError("OpenAlex source page checksum changed")
                snapshot = read_page(source_file)
                for work in snapshot["response"]["results"]:
                    if partition.get('record_month_filter') and work['publication_date'][:7]+'-01'!=partition['record_month_filter']:
                        continue
                    if work["id"] in identifiers:
                        raise ValueError("Duplicate work ID across source partitions")
                    identifiers.add(work["id"])
                    count += 1
                    authorships = work.get("authorships") or []
                    full = False
                    if work.get("is_authors_truncated"):
                        singleton_file = raw_directory / "full_authorships" / (work["id"].split("/")[-1] + ".json.gz")
                        if singleton_file.exists():
                            singleton = read_page(singleton_file)["response"]
                        else:
                            params = {"select": SELECT}
                            singleton, headers = client.get("works/" + work["id"].split("/")[-1], params)
                            save_page(singleton_file, params, singleton, headers)
                        if singleton.get("id") != work["id"] or singleton.get("is_authors_truncated"):
                            raise ValueError("Could not resolve truncated publication authorships")
                        authorships = singleton.get("authorships") or []
                        full = True
                        resolved_count += 1
                        authorship_sources.append({"work_id": work["id"], "path": str(singleton_file), "sha256": sha256(singleton_file)})
                    institutions = sorted({institution["id"] for author in authorships for institution in author.get("institutions", [])
                                           if re.fullmatch(r"https://openalex.org/I\d+", institution.get("id") or "")})
                    abstract, abstract_status = reconstruct_abstract(work.get("abstract_inverted_index"))
                    title = work.get("display_name") or ""
                    aliases_found, fields = match_work(title, abstract, alias_groups[partition["technology_id"]])
                    status = "matched" if aliases_found else "no_approved_alias_in_available_text"
                    evidence = ''
                    if rules:
                        aliases_found,fields,status,evidence=classify(partition['technology_id'],work['id'],title,abstract,
                                                                   alias_groups[partition['technology_id']],rules)
                        override_keys_seen.add((partition['technology_id'],work['id']))
                    if work.get('type') not in config['openalex'].get('types', ['article','preprint']):
                        status,evidence='excluded_source_publication_type','Source type is outside configured research-publication eligibility.'
                    matched_count += status == 'matched'
                    row = {"work_id": work["id"], "doi": work.get("doi"), "technology_id": partition["technology_id"],
                           "topic_id": partition["topic_id"], "title": title, "publication_date": work["publication_date"],
                           "month": partition["month"], "institution_ids": institutions, "matched_aliases": aliases_found,
                           "matched_fields": fields, "abstract_status": abstract_status, "match_status": status,
                           "source_file": str(source_file), "metadata_observed_at": snapshot["observed_at"],
                           "full_authorships_resolved": full}
                    row.update(abstract=abstract,publication_type=work.get('type'),review_evidence=evidence)
                    stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            if count != partition["publication_count"]:
                raise ValueError("Prepared publication count differs from acquired partition")
            total += count
    if rules and not set(rules['overrides']) <= override_keys_seen:
        raise ValueError('Research review override does not match an acquired record')
    write_json(interim / "preparation.json", {"candidate_publications": total, "matched_publications": matched_count,
               "resolved_truncated_authorships": resolved_count, "authorship_sources": authorship_sources,
               "aliases_sha256": sha256(config["aliases"]), "acquisition_sha256": sha256(raw_directory / "acquisition.json"),
               'matching_rules_sha256':sha256(config['matching_rules']) if rules else None})
    return file


def aggregate_monthly(works, calendar):
    works = works.dropDuplicates(["technology_id", "work_id"])
    counts = works.groupBy("technology_id", "month").agg(F.countDistinct("work_id").alias("publication_count"))
    institutions = works.select("technology_id", "month", F.explode("institution_ids").alias("institution_id")).groupBy("technology_id", "month").agg(F.countDistinct("institution_id").alias("unique_institutions"))
    return calendar.join(counts, ["technology_id", "month"], "left").join(institutions, ["technology_id", "month"], "left").fillna(0).orderBy("technology_id", "month")


def run(spark, config, acquisition_path, run_name):
    if Path(run_name).name != run_name:
        raise ValueError("run_name must be a directory name")
    output = config["paths"]["outputs"] / run_name
    output.mkdir(parents=True, exist_ok=False)
    prepared = prepare(config, acquisition_path, run_name)
    works = spark.read.schema(WORK_SCHEMA).json(str(prepared)).withColumn("month", F.to_date("month")).cache()
    technologies = read_csv(config["technology_map"])
    ids = sorted({row["technology_id"] for row in technologies})
    calendar = spark.createDataFrame([(tech, month) for tech in ids for month in months(config["start_month"], config["end_month"])],
                                     "technology_id string,month string").withColumn("month", F.to_date("month"))
    matched = works.filter("match_status = 'matched'")
    unmatched = works.filter("match_status <> 'matched'")
    monthly = aggregate_monthly(matched, calendar).cache()
    topic_monthly = aggregate_monthly(works, calendar).cache()
    quality = works.groupBy("technology_id", "month").agg(
        F.countDistinct("work_id").alias("candidate_publications"),
        F.sum(F.when(F.col("match_status") == "matched", 1).otherwise(0)).alias("matched_publications"),
        F.sum(F.when(F.col("abstract_status") == "missing", 1).otherwise(0)).alias("missing_abstracts"),
        F.sum(F.when(F.size("institution_ids") == 0, 1).otherwise(0)).alias("publications_without_institution"))
    quality = calendar.join(quality, ["technology_id", "month"], "left").fillna(0).orderBy("technology_id", "month")
    expected_keys = {(tech, month) for tech in ids for month in months(config["start_month"], config["end_month"])}
    rows = [row.asDict() for row in monthly.collect()]
    if {(row["technology_id"], str(row["month"])) for row in rows} != expected_keys or len(rows)!=len(expected_keys):
        raise ValueError("Research technology-month calendar is incomplete")
    silver = config["paths"]["silver"] / run_name
    matched.write.partitionBy("month").parquet(str(silver / "matched_publications"))
    unmatched.write.partitionBy("month").parquet(str(silver / "unmatched_publications"))
    monthly.write.partitionBy("month").parquet(str(config["paths"]["gold"] / run_name))
    write_csv(output / "research_monthly.csv", rows, monthly.columns)
    write_csv(output / "research_topic_monthly.csv", [row.asDict() for row in topic_monthly.collect()], topic_monthly.columns)
    write_csv(output / "research_quality.csv", [row.asDict() for row in quality.collect()], quality.columns)
    write_csv(output / "technology_topic_map.csv", technologies, list(technologies[0]))
    # Every excluded work retains its ID and reason; do not silently discard it.
    audit = unmatched.select("work_id", "technology_id", "month", "title", "match_status", "abstract_status", "source_file", "review_evidence")
    write_csv(output / "unmatched_publications.csv", (row.asDict() for row in audit.toLocalIterator()), audit.columns)
    preparation = json.loads(prepared.with_name("preparation.json").read_text())
    write_json(output / "run.json", {**preparation, "technology_count": len(ids), "monthly_rows": len(rows),
        "start_month": config["start_month"], "end_month": config["end_month"],
        "publication_count_total": sum(row["publication_count"] for row in rows),
        "topic_map_sha256": sha256(config["technology_map"]),
        "cross_source_alignment": "Validate separately with source_readiness after both sources exist; Step 10 does not depend on Step 12.",
        "measurement_rule": "Mapped primary topic AND contextual approved phrase; configured source type, genre/scope gates and reviewed dispositions.",
        "dictionary_version": json.loads(Path(config['dictionary_lock']).read_text())['version'] if config.get('dictionary_lock') else None,
        "coverage_complete": True, "historical_metadata_snapshot": False,
        "limitations": ["Current OpenAlex metadata/classification applied to historical publication dates.",
            "Conservative text matching can miss relevant works with unavailable abstracts or unlisted terminology.",
            "Institution counts use known author affiliations; missing source affiliations are reported.",
            "Topic-only comparison table is broader than the canonical technology definitions."]})
    works.unpersist(); monthly.unpersist(); topic_monthly.unpersist()
    return output
