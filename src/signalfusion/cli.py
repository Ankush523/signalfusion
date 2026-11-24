"""Explicit batch commands; discovery never auto-approves a repository."""
import argparse

from signalfusion.config import load_config, load_research_config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="config/developer.yml")
    commands = parser.add_subparsers(dest="command", required=True)
    discover = commands.add_parser("discover-repos")
    discover.add_argument("--run", required=True)
    discover.add_argument("--proposed", action="store_true", help="Generate review candidates from pending aliases")
    discover.add_argument("--resume", action="store_true", help="Reuse saved search pages after an interrupted run")
    seeds = commands.add_parser("seed-repos")
    seeds.add_argument("--seeds", default="config/github_repository_seeds.csv")
    seeds.add_argument("--run", required=True)
    build = commands.add_parser("build-repo-map")
    build.add_argument("--candidates", required=True)
    sample = commands.add_parser("review-sample")
    sample.add_argument("--candidates", required=True)
    sample.add_argument("--output", required=True)
    sample.add_argument("--per-technology", type=int, default=5)
    download = commands.add_parser("download-archive")
    download.add_argument("--start", required=True, help="UTC hour, e.g. 2024-11-01T00:00:00")
    download.add_argument("--end", required=True, help="Exclusive UTC end hour")
    monthly = commands.add_parser("developer-monthly")
    monthly.add_argument("--repo-map", required=True)
    monthly.add_argument("--coverage", nargs="+", required=True)
    monthly.add_argument("--run", required=True)
    mirror = commands.add_parser("developer-mirror")
    mirror.add_argument("--repo-map", required=True)
    mirror.add_argument("--mirror-directory", default="data/bronze/gharchive/mirror")
    mirror.add_argument("--run", required=True)
    acquisition = commands.add_parser("fetch-mirror")
    acquisition.add_argument("--repo-map", required=True)
    acquisition.add_argument("--directory", default="data/bronze/gharchive/mirror")
    research_fetch = commands.add_parser("fetch-research")
    research_fetch.add_argument("--run", required=True)
    research_fetch.add_argument('--periods',action='store_true')
    research_fetch.add_argument('--reuse-acquisition')
    research_build = commands.add_parser("research-monthly")
    research_build.add_argument("--acquisition", required=True)
    research_build.add_argument("--run", required=True)
    discovery = commands.add_parser('discover-topics')
    discovery.add_argument('--run',required=True)
    discovery.add_argument('--discovery-config',default='config/discovery.yml')
    aliases=commands.add_parser('discover-aliases')
    aliases.add_argument('--acquisition',required=True)
    aliases.add_argument('--run',required=True)
    smoke = commands.add_parser("spark-smoke")
    smoke.add_argument("--archive", help="Optionally validate a real downloaded archive")
    smoke.add_argument("--report", default="outputs/tables/github/archive_smoke.json")
    args = parser.parse_args()
    if args.command=='discover-topics':
        from signalfusion.discovery.openalex_topics import load_config as load_discovery_config
        config=load_discovery_config(args.discovery_config)
    elif args.command in ("fetch-research", "research-monthly",'discover-aliases'):
        config = load_research_config("config/research.yml" if args.config == "config/developer.yml" else args.config)
    else:
        config = load_config(args.config)
    if config.get('dictionary_lock') and args.command in ('build-repo-map','developer-monthly','developer-mirror','research-monthly'):
        from signalfusion.matching.dictionary import verify_freeze
        verify_freeze(config['dictionary_lock'])
    if args.command == "discover-repos":
        from signalfusion.ingest.github_repos import discover
        print(discover(config, args.run, proposed=args.proposed, resume=args.resume))
    elif args.command == "seed-repos":
        from signalfusion.ingest.github_repos import seed_candidates
        print(seed_candidates(config, args.seeds, args.run))
    elif args.command == "build-repo-map":
        from signalfusion.ingest.github_repos import build_reviewed_map
        print(build_reviewed_map(config, args.candidates))
    elif args.command == "review-sample":
        from signalfusion.evaluation.github_review import review_sample
        print(f"Wrote {review_sample(args.candidates, args.output, args.per_technology)} review rows")
    elif args.command == "download-archive":
        from signalfusion.ingest.gharchive import download
        print(download(config, args.start, args.end))
    elif args.command == "fetch-mirror":
        from signalfusion.ingest.gharchive_mirror import acquire
        print(acquire(config, args.repo_map, args.directory))
    elif args.command == "fetch-research":
        from signalfusion.ingest.openalex import fetch_research,fetch_research_periods
        print(fetch_research_periods(config,args.run,args.reuse_acquisition) if args.periods else fetch_research(config, args.run))
    elif args.command=='discover-aliases':
        from signalfusion.matching.chroma_aliases import run
        print(run(config,args.acquisition,args.run))
    else:
        from signalfusion.spark import session
        spark = session(config)
        try:
            if args.command == "spark-smoke":
                assert spark.range(10).groupBy().sum().first()[0] == 45
                if args.archive:
                    from pyspark.sql import functions as F
                    from signalfusion.transform.developer_monthly import EVENT_SCHEMA, prepare_events
                    from signalfusion.io import sha256, write_json
                    raw = (spark.read.schema(EVENT_SCHEMA).json(args.archive)
                           .withColumn("source_file", F.input_file_name()).cache())
                    count = raw.count()
                    valid, invalid = prepare_events(raw, "2011-01-01", "2100-01-01")
                    invalid_count = invalid.count()
                    write_json(args.report, {"archive": args.archive, "sha256": sha256(args.archive),
                        "raw_events": count, "invalid_events": invalid_count,
                        "events_by_type": {r.type: r['count'] for r in valid.groupBy("type").count().collect()},
                        "status": "passed" if count and not invalid_count else "failed",
                        "scope": "One-hour ingestion smoke check; not monthly technology metrics"})
                    raw.unpersist()
                    if not count or invalid_count:
                        raise ValueError("Archive smoke test failed; inspect report")
                print("Spark smoke test passed")
            elif args.command == "developer-mirror":
                from signalfusion.transform.mirror_developer_monthly import run
                print(run(spark, config, args.repo_map, args.mirror_directory, args.run))
            elif args.command == "research-monthly":
                from signalfusion.transform.research_monthly import run
                print(run(spark, config, args.acquisition, args.run))
            elif args.command=='discover-topics':
                from signalfusion.discovery.rank_topics import run
                print(run(spark,config,args.run))
            else:
                from signalfusion.transform.developer_monthly import run
                print(run(spark, config, args.repo_map, args.coverage, args.run))
        finally:
            spark.stop()


if __name__ == "__main__":
    main()
