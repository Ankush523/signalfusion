"""Check source CSV calendars and numeric contracts before a Gold join."""
from datetime import date
from pathlib import Path

from signalfusion.config import months
from signalfusion.io import read_csv, sha256, write_json


def indexed_rows(path, required):
    rows = read_csv(path)
    indexed = {}
    for row in rows:
        if not set(required) <= row.keys():
            raise ValueError(f"Missing required columns in {path}")
        month = date.fromisoformat(row["month"])
        if month.day != 1:
            raise ValueError("Source month must be the first day")
        key = row["technology_id"], row["month"]
        if key in indexed:
            raise ValueError(f"Duplicate technology-month row in {path}: {key}")
        for column in required:
            if column in ("technology_id", "month"):
                continue
            value = row[column]
            if value and (not value.isdecimal() or int(value) < 0):
                raise ValueError(f"Invalid nonnegative integer: {path} {key} {column}")
        indexed[key] = row
    return indexed


def assess(research, developer, technology_reference, start, end, output, media=None):
    technologies = {row["technology_id"] for row in read_csv(technology_reference)}
    expected = {(tech, month) for tech in technologies for month in months(start, end)}
    research_rows = indexed_rows(research, ["technology_id", "month", "publication_count", "unique_institutions"])
    developer_rows = indexed_rows(developer, ["technology_id", "month", "push_events", "active_repositories"])
    if set(research_rows) != expected or set(developer_rows) != expected:
        raise ValueError("Source calendars do not match the shared technology scope")
    if any(not row["publication_count"] or not row["unique_institutions"] for row in research_rows.values()):
        raise ValueError("Research table has missing primary/secondary counts")
    incomplete = []
    for key, row in developer_rows.items():
        if not row["push_events"] or not row["active_repositories"]:
            if row.get("coverage_status") != "incomplete_source":
                raise ValueError("Unexplained missing developer metric")
            incomplete.append({"technology_id": key[0], "month": key[1], "reason": row["coverage_status"]})
    result = {"status": "awaiting_media_source", "technology_count": len(technologies), "monthly_rows_per_source": len(expected),
              "research_developer_calendars_match": True, "research_counts_complete": True,
              "incomplete_developer_primary_rows": incomplete, "research_sha256": sha256(research),
              "developer_sha256": sha256(developer), "media_required_columns": ["technology_id", "month", "unique_articles", "distinct_sources"],
              "media_requirement": "Count distinct normalized article URLs; same technology IDs and complete-month calendar.",
              "scoring_note": "Exclude or explicitly handle developer source-incomplete rows. Never fill unknown activity with zero."}
    if media:
        media_rows=indexed_rows(media,['technology_id','month','unique_articles','distinct_sources'])
        if set(media_rows)!=expected:raise ValueError('Media calendar does not match shared scope')
        for row in media_rows.values():
            if row.get('coverage_status') not in ['complete','incomplete_source']:
                raise ValueError('Unsupported media coverage status')
            complete=row.get('coverage_status')=='complete'
            if any((row[k]=='')==complete for k in ['unique_articles','distinct_sources']):
                raise ValueError('Media missingness contradicts coverage')
        result.update(status='ready_with_documented_source_gaps',media_calendar_matches=True,media_sha256=sha256(media))
    write_json(output, result)
    return result
