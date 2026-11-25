import re

import pytest

from signalfusion.ingest.gdelt import build_sql, context_regex, phrase_regex
from signalfusion.transform.media_monthly import build_coverage, build_monthly


def test_phrase_regex_accepts_separators_and_whole_words():
    pattern = re.compile(phrase_regex("multi agent systems"))
    assert pattern.search("new multi-agent systems for robots")
    assert pattern.search("multi_agent systems")
    assert not pattern.search("multi agent systemsx")


def test_context_regex_handles_multiword_terms():
    pattern = re.compile(context_regex("software;artificial intelligence"))
    assert pattern.search("an artificial-intelligence lab")
    assert not pattern.search("softwares")
    assert context_regex("") == ""


def test_context_must_appear_outside_alias():
    alias, ctx = phrase_regex("multi agent"), context_regex("agent;robot")
    title = "multi agent negotiation"
    assert re.search(ctx, title)                       # only inside the alias
    assert not re.search(ctx, re.sub(alias, " ", title))
    assert re.search(ctx, re.sub(alias, " ", "multi agent robot swarm"))


def test_monthly_counts_distinct_urls_and_keeps_zero_rows():
    template = [{"technology_id": "SF001", "month": "2025-01-01"},
                {"technology_id": "SF001", "month": "2025-02-01"}]
    articles = [
        {"technology_id": "SF001", "month": "2025-01-01", "url_norm": "a.com/x", "source": "a.com", "counted": "true"},
        {"technology_id": "SF001", "month": "2025-01-01", "url_norm": "b.com/y", "source": "a.com", "counted": "true"},
        {"technology_id": "SF001", "month": "2025-01-01", "url_norm": "c.com/z", "source": "c.com", "counted": "false"},
    ]
    rows = build_monthly(template, articles)
    assert rows[0] == {"technology_id": "SF001", "month": "2025-01-01", "unique_articles": 2, "distinct_sources": 1}
    assert rows[1]["unique_articles"] == 0


def test_monthly_rejects_duplicate_urls_and_unknown_months():
    template = [{"technology_id": "SF001", "month": "2025-01-01"}]
    dup = {"technology_id": "SF001", "month": "2025-01-01", "url_norm": "a", "source": "s", "counted": "true"}
    with pytest.raises(ValueError):
        build_monthly(template, [dup, dup])
    with pytest.raises(ValueError):
        build_monthly(template, [dict(dup, month="2030-01-01")])


def test_coverage_flags_low_volume_and_missing_months():
    months = ["2025-01-01", "2025-02-01", "2025-03-01", "2025-04-01"]
    rows = [{"month": m, "gdelt_web_rows": v, "days_with_data": 30}
            for m, v in zip(months[:3], [100, 100, 40])]
    status = {r["month"]: r["coverage_status"] for r in build_coverage(months, rows, 0.6)}
    assert status == {"2025-01-01": "complete", "2025-02-01": "complete",
                      "2025-03-01": "partial_source_volume", "2025-04-01": "missing_source"}


def test_sql_uses_only_supplied_aliases_and_window():
    config = {"start_month": "2024-11-01", "end_month": "2026-10-01", "dictionary_version": "1.0.0",
              "bigquery": {"project": "p", "dataset": "d", "source_table": "s.t.u",
                           "tables": {"articles": "a", "coverage": "c"}}}
    aliases = [{"technology_id": "SF001", "alias": "cellular automata",
                "alias_re": phrase_regex("cellular automata"), "context_re": ""}]
    sql = build_sql(config, aliases)
    assert "TIMESTAMP('2024-11-01')" in sql and "TIMESTAMP('2026-11-01')" in sql
    assert "'SF001'" in sql and "SourceCollectionIdentifier = 1" in sql
