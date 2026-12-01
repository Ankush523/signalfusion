"""Media monthly table v1.1 (Step 13 review fixes).

Inputs exported from BigQuery by `signalfusion.ingest.gdelt` (mode=gal_candidates):
- candidates CSV: raw GDELT Article List rows whose headline/description contain
  an approved alias (gdelt_seen_at, url, source, outlet, lang, title, description);
- daily coverage CSV: day, gal_rows.

Outputs (run folder under outputs/tables/media/):
- media_monthly.csv — contract columns plus coverage columns. For months with
  incomplete source coverage the primary metrics are blank (unknown) and the
  observed counts are kept as lower bounds, mirroring developer_monthly.csv.
- media_articles.csv — one row per technology x normalized URL (counted or not).
- media_match_audit.csv — every raw candidate x technology decision with reason.
- media_coverage.csv — day-level coverage summarised per month.
- run.json — provenance.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from signalfusion.ingest.gdelt import load_media_config
from signalfusion.ingest.media_snapshot import freeze_inputs, verify_inputs
from signalfusion.io import read_csv, sha256, write_csv, write_json
from signalfusion.matching.media import clean_text, coverage_by_month, load_rules, match_article, normalize_url
from signalfusion.matching.media import TEXT_NORMALIZATION_VERSION
from signalfusion.matching.media import article_ineligibility
from signalfusion.matching.temporal import temporal_status

MONTHLY_COLUMNS = ["technology_id", "month", "unique_articles", "distinct_sources", "coverage_status",
                   "incomplete_source_days", "observed_unique_articles", "observed_distinct_sources"]
ARTICLE_COLUMNS = ["technology_id", "month", "first_seen_at", "url_norm", "url", "source", "outlet", "lang",
                   "title", "matched_aliases", "counted", "reasons", "review_note", "raw_rows",
                   "review_status", "publication_date_status", "url_date_hint", "publisher_date"]
AUDIT_COLUMNS = ["technology_id", "gdelt_seen_at", "url", "url_norm", "source", "title", "matched_aliases",
                 "decision", "reason"]
COVERAGE_COLUMNS = ["month", "calendar_days", "days_with_data", "low_volume_days", "incomplete_source_days",
                    "incomplete_days_list", "gal_rows", "coverage_status"]


def _month(ts):
    return ts[:7] + "-01"


def build_articles(candidates, rules, months):
    """Return (articles, audit). Articles are unique per technology x url_norm."""
    allowed = set(months)
    articles, audit = {}, []
    for row in candidates:
        seen = row["gdelt_seen_at"].replace(" UTC", "").replace(" ", "T")
        month = _month(seen)
        if month not in allowed:
            continue
        url_norm = normalize_url(row["url"], rules.get("publisher_rules"))
        if not url_norm:
            continue
        for d in match_article(row.get("title"), row.get("description"), rules, url_norm):
            audit.append({"technology_id": d["technology_id"], "gdelt_seen_at": seen, "url": row["url"],
                          "url_norm": url_norm, "source": row.get("source", ""),
                          "title": clean_text(row.get("title"))[:300], "matched_aliases": d["matched_aliases"],
                          "decision": d["decision"], "reason": d["reason"]})
            key = (d["technology_id"], url_norm)
            art = articles.get(key)
            if art is None or seen < art["first_seen_at"]:
                prev = art
                art = {"technology_id": d["technology_id"], "month": month, "first_seen_at": seen,
                       "url_norm": url_norm, "url": row["url"], "source": (row.get("source") or "").lower(),
                       "outlet": row.get("outlet", ""), "lang": row.get("lang", ""),
                       "title": clean_text(row.get("title"))[:300],
                       "aliases": set(), "counted": False, "reasons": set(), "raw_rows": 0}
                if prev:
                    art["aliases"] |= prev["aliases"]; art["reasons"] |= prev["reasons"]
                    art["counted"] = prev["counted"]; art["raw_rows"] = prev["raw_rows"]
                articles[key] = art
            art["aliases"].update(d["matched_aliases"].split(";"))
            art["raw_rows"] += 1
            if d["decision"] == "counted":
                art["counted"] = True
            else:
                art["reasons"].add(d["reason"])
    for (tech, url_norm), ov in (rules.get("overrides") or {}).items():
        art = articles.get((tech, url_norm))
        if art is None:
            raise ValueError(f"review override does not match any candidate: {tech} {url_norm}")
        art["counted"] = ov["decision"] == "counted"
        art["reasons"] = set() if art["counted"] else {"manual_review"}
        art["review_note"] = ov["reason"]
        art['review_status'] = ov['decision']
        if ov.get('publisher_date'):
            art['publisher_date'] = ov['publisher_date']
            art['publication_date_status'] = 'reviewed_publisher_date'
        audit.append({"technology_id": tech, "gdelt_seen_at": art["first_seen_at"], "url": art["url"],
                      "url_norm": url_norm, "source": art["source"], "title": art["title"],
                      "matched_aliases": ";".join(sorted(art["aliases"])),
                      "decision": ov["decision"], "reason": "manual_review"})
    rows = []
    for art in sorted(articles.values(), key=lambda a: (a["technology_id"], a["first_seen_at"], a["url_norm"])):
        art.setdefault('review_status', 'rule_decision')
        art.setdefault('publication_date_status','unknown_publisher_date')
        art['url_date_hint'] = ''
        required_reason = article_ineligibility(art['url_norm'],art['title'],rules) if rules.get('mandatory_article_eligibility') else ''
        publisher = rules.get('publisher_dates',{}).get(art['url_norm'])
        if publisher:
            art['publication_date_status'] = publisher['status']
            art['publisher_date'] = publisher.get('publisher_date','')
            publication_month = publisher.get('publisher_month','')
            if publication_month and publication_month < min(allowed)[:7]:
                required_reason = 'publisher_confirmed_pre_window_article'
            elif publication_month and publication_month > art['month'][:7]:
                required_reason = 'quarantined_publisher_date_after_detection_month'
            elif publisher['status']=='conflicting_publisher_dates':
                required_reason = 'quarantined_publisher_date_conflict'
        if required_reason and art['counted']:
            art['counted'] = False
            art['review_status'] = 'quarantined' if required_reason.startswith('quarantined') else 'rejected'
            art['reasons'].add(required_reason)
            audit.append(dict(technology_id=art['technology_id'],gdelt_seen_at=art['first_seen_at'],url=art['url'],
                url_norm=art['url_norm'],source=art['source'],title=art['title'],matched_aliases=';'.join(sorted(art['aliases'])),
                decision=art['review_status'],reason=required_reason))
        if rules.get('temporal_eligibility'):
            reason,basis,hint = temporal_status(art['url_norm'], art['month'], min(allowed), max(allowed))
            art['publication_date_status'] = art['publication_date_status'] if publisher or art.get('publisher_date') else basis
            art['url_date_hint'] = hint
            if reason and art['counted']:
                art['counted'] = False
                art['review_status'] = 'quarantined'
                art['reasons'].add(reason)
                audit.append(dict(technology_id=art['technology_id'],gdelt_seen_at=art['first_seen_at'],url=art['url'],
                    url_norm=art['url_norm'],source=art['source'],title=art['title'],matched_aliases=';'.join(sorted(art['aliases'])),
                    decision='quarantined',reason=reason))
        rows.append(dict(art, review_note=art.get("review_note", ""),
                         matched_aliases=";".join(sorted(art["aliases"])),
                         counted=str(art["counted"]).lower(),
                         reasons="" if art["counted"] else ";".join(sorted(art["reasons"]))))
    return rows, audit


def build_monthly(template_rows, articles, coverage):
    status = {c["month"]: c for c in coverage}
    urls, sources = defaultdict(set), defaultdict(set)
    for a in articles:
        if a["counted"] == "true":
            urls[(a["technology_id"], a["month"])].add(a["url_norm"])
            sources[(a["technology_id"], a["month"])].add(a["source"])
    out = []
    for t in template_rows:
        key = (t["technology_id"], t["month"])
        cov = status[t["month"]]
        complete = cov["coverage_status"] == "complete"
        n, s = len(urls[key]), len(sources[key])
        out.append({"technology_id": key[0], "month": key[1],
                    "unique_articles": n if complete else "", "distinct_sources": s if complete else "",
                    "coverage_status": cov["coverage_status"],
                    "incomplete_source_days": cov["incomplete_source_days"],
                    "observed_unique_articles": n, "observed_distinct_sources": s})
    return out


def run(config, candidates_path, daily_coverage_path, run_name):
    if Path(run_name).name != run_name or run_name in ('', '.', '..'):
        raise ValueError('Run name must be a single directory name')
    out = config['paths']['outputs']/run_name
    if out.exists():
        raise ValueError(f'Media output already exists: {out}')
    config, inputs, input_manifest = freeze_inputs(config, candidates_path, daily_coverage_path, run_name)
    rules_path = config["root"] / config["media_rules"]
    rules = load_rules(config["aliases"], rules_path)
    template = read_csv(config["template"])
    months = sorted({r["month"] for r in template})
    coverage = coverage_by_month(months, read_csv(inputs['daily_coverage']['path']), config["coverage"]["min_daily_volume_ratio"])
    candidates = read_csv(inputs['candidates']['path'])
    articles, audit = build_articles(candidates, rules, months)
    monthly = build_monthly(template, articles, coverage)
    verify_inputs(input_manifest)
    write_csv(out / "media_monthly.csv", monthly, MONTHLY_COLUMNS)
    write_csv(out / "media_articles.csv", articles, ARTICLE_COLUMNS)
    write_csv(out / "media_match_audit.csv", audit, AUDIT_COLUMNS)
    write_csv(out / "media_coverage.csv", coverage, COVERAGE_COLUMNS)
    (out/'query.sql').write_text(Path(inputs['generated_query']['path']).read_text())
    reasons = defaultdict(int)
    for a in audit:
        reasons[a["reason"] or "counted"] += 1
    write_json(out / "run.json", {
        "generated_at": datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds") + "Z",
        "dictionary_version": config["dictionary_version"],
        "media_rules_version": rules["version"],
        "text_normalization_version": TEXT_NORMALIZATION_VERSION,
        "input_manifest": str(input_manifest.resolve()),
        "input_manifest_sha256": sha256(input_manifest),
        "inputs": inputs,
        "acquisition_verification": "Caller-supplied raw exports; generated SQL is saved, but a BigQuery execution is not independently verified.",
        "aliases_sha256": sha256(config["aliases"]),
        "media_rules_sha256": sha256(rules_path),
        "source_table": config["bigquery"]["source_table"],
        "eligible_text": "title + description (URLs never matched)",
        "candidate_rows": len(candidates),
        "audit_decisions": dict(sorted(reasons.items())),
        "articles": len(articles),
        "counted_articles": sum(a["counted"] == "true" for a in articles),
        "monthly_rows": len(monthly),
        "incomplete_months": [c["month"] for c in coverage if c["coverage_status"] != "complete"],
    })
    return out


def main():  # pragma: no cover
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='config/media_v1_4.yml')
    parser.add_argument('--run', required=True)
    parser.add_argument('--candidates', required=True)
    parser.add_argument('--daily-coverage', required=True)
    args = parser.parse_args()
    output = run(load_media_config(args.config), args.candidates, args.daily_coverage, args.run)
    print(f'wrote {output}')


if __name__ == "__main__":  # pragma: no cover
    main()
