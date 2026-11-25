"""Tests for the Step 13 review fixes (media v1.1)."""
from pathlib import Path

import pytest

from signalfusion.matching.media import coverage_by_month, load_rules, match_article, normalize_url
from signalfusion.transform.media_monthly_v1_1 import build_articles, build_monthly

ROOT = Path(__file__).resolve().parent.parent
ALIASES = ROOT / "outputs/handoff/rahul/gdelt_aliases_v1.csv"
RULES = ROOT / "config/media_rules_v1.1.yml"


@pytest.fixture(scope="module")
def rules():
    return load_rules(ALIASES, RULES)


def decision(rules, title, desc="", tech=None):
    out = match_article(title, desc, rules)
    return {d["technology_id"]: d for d in out} if tech is None else next(
        (d for d in out if d["technology_id"] == tech), None)


# --- review item 3: URL normalization -----------------------------------------
def test_trailing_slash_after_tracking_removal_is_one_article():
    a = normalize_url("https://www.newswise.com/articles/foo-bar/?sc=rsla&utm_source=x")
    b = normalize_url("https://newswise.com/articles/foo-bar")
    assert normalize_url("https://www.newswise.com/articles/foo-bar/?utm_source=x") == b
    assert a == "newswise.com/articles/foo-bar?sc=rsla"  # non-tracking param kept


def test_article_ids_in_query_are_preserved():
    a = normalize_url("https://example.com/news.php?id=101&utm_medium=rss")
    b = normalize_url("https://example.com/news.php?id=102")
    assert a != b and a == "example.com/news.php?id=101"


def test_param_order_scheme_fragment_and_host_prefix():
    assert normalize_url("http://m.Example.com/A/Story?b=2&a=1#top") == \
           normalize_url("https://example.com/A/Story?a=1&b=2")
    assert normalize_url("https://example.com/A/Story") != normalize_url("https://example.com/a/story")
    assert normalize_url("https://site.com/story/amp/") == "site.com/story"


# --- review item 1: eligibility & exclusions ---------------------------------------
def test_url_paths_are_never_used(rules):
    # alias only in what would be a URL category: no headline/description match at all
    assert decision(rules, "Wavelynx launches Apex reader module", "") == {}


def test_physical_access_control_rejected(rules):
    d = decision(rules, "New cloud access control platform for smart locks and door readers",
                 "identity management for buildings", "SF015")
    assert d["decision"] == "rejected" and d["reason"] == "physical_access_control"


def test_software_access_control_counted(rules):
    d = decision(rules, "Role-based access control comes to Kubernetes",
                 "New authorization features for cloud software", "SF015")
    assert d["decision"] == "counted"


def test_biological_genetic_programming_rejected(rules):
    d = decision(rules, "How genetic programming of cells shapes embryo development", "", "SF004")
    assert d["decision"] == "rejected"


def test_computational_genetic_programming_counted(rules):
    d = decision(rules, "Genetic programming finds faster sorting algorithms", "", "SF004")
    assert d["decision"] == "counted"


def test_non_article_pages_rejected(rules):
    d = decision(rules, "Cellular automata Archives", "", "SF001")
    assert d["reason"] == "non_article_page"


# --- review item 2: multi-agent context ----------------------------------------------
def test_multi_agent_ai_counted_with_versioned_context(rules):
    d = decision(rules, "Microsoft unveils multi-agent AI orchestration in Copilot Studio", "", "SF002")
    assert d["decision"] == "counted"


def test_alias_cannot_satisfy_own_context(rules):
    d = decision(rules, "Multi-agent negotiation explained", "", "SF002")
    assert d["decision"] == "rejected" and d["reason"] == "context_within_alias_only"


# --- review item 4: coverage --------------------------------------------------------
def _daily(month, n_days, value=100, skip=()):
    import calendar
    y, m = int(month[:4]), int(month[5:7])
    return [{"day": f"{y}-{m:02d}-{d:02d}", "gal_rows": value}
            for d in range(1, min(n_days, calendar.monthrange(y, m)[1]) + 1) if d not in skip]


def test_month_missing_one_day_is_incomplete():
    daily = _daily("2025-07-01", 31, skip={31}) + _daily("2025-08-01", 31)
    cov = {c["month"]: c for c in coverage_by_month(["2025-07-01", "2025-08-01"], daily, 0.5)}
    assert cov["2025-07-01"]["coverage_status"] == "incomplete_source"
    assert cov["2025-07-01"]["incomplete_source_days"] == 1
    assert cov["2025-08-01"]["coverage_status"] == "complete"


def test_low_volume_day_is_incomplete():
    daily = _daily("2025-06-01", 30)
    daily[0]["gal_rows"] = 10
    cov = coverage_by_month(["2025-06-01"], daily, 0.5)[0]
    assert cov["coverage_status"] == "incomplete_source" and cov["low_volume_days"] == 1


def test_incomplete_month_primary_metrics_unknown_observed_kept(rules):
    template = [{"technology_id": "SF001", "month": "2025-06-01"},
                {"technology_id": "SF001", "month": "2025-08-01"}]
    candidates = [
        {"gdelt_seen_at": "2025-06-03 10:00:00 UTC", "url": "https://a.com/x", "source": "a.com",
         "title": "Cellular automata in art", "description": ""},
        {"gdelt_seen_at": "2025-08-03 10:00:00 UTC", "url": "https://b.com/y/", "source": "b.com",
         "title": "Cellular automata in art", "description": ""},
        {"gdelt_seen_at": "2025-08-04 10:00:00 UTC", "url": "https://www.b.com/y?utm_source=z", "source": "b.com",
         "title": "Cellular automata in art", "description": ""},
    ]
    articles, audit = build_articles(candidates, rules, ["2025-06-01", "2025-08-01"])
    assert len(articles) == 2 and len(audit) == 3
    coverage = [{"month": "2025-06-01", "coverage_status": "incomplete_source", "incomplete_source_days": 16},
                {"month": "2025-08-01", "coverage_status": "complete", "incomplete_source_days": 0}]
    june, aug = build_monthly(template, articles, coverage)
    assert june["unique_articles"] == "" and june["observed_unique_articles"] == 1
    assert aug["unique_articles"] == 1 and aug["distinct_sources"] == 1
