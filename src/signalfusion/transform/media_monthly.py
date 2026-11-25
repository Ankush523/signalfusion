"""Build `media_monthly.csv` (Rahul's handoff contract) from exported GDELT matches.

Inputs (exported from BigQuery by `signalfusion.ingest.gdelt`):
- articles CSV: one row per technology x normalized URL, with `counted`;
- coverage CSV: GDELT web rows per month.

Output contract (outputs/handoff/rahul/README.md)::

    technology_id,month,unique_articles,distinct_sources

Every technology x month from the template is present. Zero means GDELT had
data that month and nothing matched; GDELT's own volume per month is reported
separately in `gdelt_coverage.csv` and never substituted into the counts.
"""
import argparse
import statistics
from collections import defaultdict

from signalfusion.ingest.gdelt import load_media_config
from signalfusion.io import read_csv, sha256, write_csv, write_json

MONTHLY_COLUMNS = ["technology_id", "month", "unique_articles", "distinct_sources"]
COVERAGE_COLUMNS = ["month", "gdelt_web_rows", "days_with_data", "ratio_to_median", "coverage_status"]


def _truthy(value):
    return str(value).strip().lower() in ("true", "1", "yes")


def build_monthly(template_rows, article_rows):
    keys = [(r["technology_id"], r["month"]) for r in template_rows]
    if len(set(keys)) != len(keys):
        raise ValueError("template has duplicate technology/month rows")
    known = set(keys)
    urls, sources = defaultdict(set), defaultdict(set)
    seen = set()
    for row in article_rows:
        if not _truthy(row["counted"]):
            continue
        key = (row["technology_id"], row["month"])
        if key not in known:
            raise ValueError(f"article outside template: {key}")
        ident = (row["technology_id"], row["url_norm"])
        if ident in seen:
            raise ValueError(f"duplicate normalized URL for technology: {ident}")
        seen.add(ident)
        urls[key].add(row["url_norm"])
        if row.get("source"):
            sources[key].add(row["source"].strip().lower())
    return [
        {"technology_id": t, "month": m, "unique_articles": len(urls[(t, m)]),
         "distinct_sources": len(sources[(t, m)])}
        for t, m in keys
    ]


def build_coverage(months, coverage_rows, partial_ratio):
    by_month = {r["month"]: r for r in coverage_rows}
    volumes = [int(by_month[m]["gdelt_web_rows"]) for m in months if m in by_month]
    median = statistics.median(volumes) if volumes else 0
    out = []
    for m in months:
        row = by_month.get(m)
        if row is None:
            out.append({"month": m, "gdelt_web_rows": "", "days_with_data": "",
                        "ratio_to_median": "", "coverage_status": "missing_source"})
            continue
        rows = int(row["gdelt_web_rows"])
        ratio = rows / median if median else 0
        out.append({"month": m, "gdelt_web_rows": rows, "days_with_data": row["days_with_data"],
                    "ratio_to_median": round(ratio, 3),
                    "coverage_status": "partial_source_volume" if ratio < partial_ratio else "complete"})
    return out


def main():  # pragma: no cover
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="config/media.yml")
    parser.add_argument("--run", required=True, help="run folder name under outputs/tables/media")
    parser.add_argument("--articles", required=True)
    parser.add_argument("--coverage", required=True)
    args = parser.parse_args()
    config = load_media_config(args.config)
    template = read_csv(config["template"])
    articles = read_csv(args.articles)
    months = sorted({r["month"] for r in template})
    monthly = build_monthly(template, articles)
    coverage = build_coverage(months, read_csv(args.coverage), config["coverage"]["partial_volume_ratio"])
    out = config["paths"]["outputs"] / args.run
    write_csv(out / "media_monthly.csv", monthly, MONTHLY_COLUMNS)
    write_csv(out / "gdelt_coverage.csv", coverage, COVERAGE_COLUMNS)
    counted = sum(_truthy(r["counted"]) for r in articles)
    write_json(out / "run.json", {
        "dictionary_version": config["dictionary_version"],
        "aliases_sha256": sha256(config["aliases"]),
        "articles_file": str(args.articles),
        "article_matches": len(articles),
        "counted_articles": counted,
        "excluded_context_within_alias_only": len(articles) - counted,
        "monthly_rows": len(monthly),
        "months": [months[0], months[-1], len(months)],
        "partial_source_months": [c["month"] for c in coverage if c["coverage_status"] != "complete"],
        "source_table": config["bigquery"]["source_table"],
        "matching": "title + URL text; approved aliases; context terms outside alias; distinct normalized URLs",
    })
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
