"""Tests for the second Step 13 review fixes (media rules v1.2)."""
from pathlib import Path

import pytest

from signalfusion.matching.media import load_rules, match_article, normalize_url

ROOT = Path(__file__).resolve().parent.parent
ALIASES = ROOT / "outputs/handoff/rahul/gdelt_aliases_v1.csv"
RULES = ROOT / "config/media_rules_v1.2.yml"


@pytest.fixture(scope="module")
def rules():
    return load_rules(ALIASES, RULES)


def norm(rules, url):
    return normalize_url(url, rules["publisher_rules"])


def decide(rules, title, desc="", tech=None, url="https://example.com/news/2025/01/01/story-123"):
    out = {d["technology_id"]: d for d in match_article(title, desc, rules, norm(rules, url))}
    return out if tech is None else out.get(tech)


# --- review item 3: publisher-specific canonicalization ------------------------------
def test_newswise_feed_parameters_merge(rules):
    a = norm(rules, "https://www.newswise.com/articles/effective-way-to-solve?ad2f=1&aid=832170")
    b = norm(rules, "https://www.newswise.com/articles/effective-way-to-solve")
    assert a == b == "newswise.com/articles/effective-way-to-solve"


def test_azom_parameter_name_case_merges_but_ids_kept(rules):
    assert norm(rules, "https://www.azom.com/news.aspx?NewsID=65475") == \
           norm(rules, "https://www.azom.com/news.aspx?newsID=65475")
    assert norm(rules, "https://www.azom.com/news.aspx?newsID=65475") != \
           norm(rules, "https://www.azom.com/news.aspx?newsID=65641")


def test_genuine_query_ids_preserved_for_other_publishers(rules):
    assert norm(rules, "https://www.webwire.com/ViewPressRel.asp?aId=339724") != \
           norm(rules, "https://www.webwire.com/ViewPressRel.asp?aId=349381")


# --- review item 2: article eligibility ----------------------------------------------
@pytest.mark.parametrize("url,title", [
    ("https://github.com/andrewosh/cellarium", "GitHub - andrewosh/cellarium: A playground for cellular automata"),
    ("https://www.securityinfowatch.com/access-identity/access-control/company/10213096/brivo-systems-inc",
     "Brivo Systems, Inc"),
    ("https://www.informationweek.com/author/chuck-gordon", "Chuck Gordon, CEO, Storable"),
    ("https://www.karriere.at/jobs/wissenschaft", "Wissenschaft Jobs | aktuell 3.500+ offen | karriere.at"),
    ("https://it-online.co.za/2025/02/06/network-engineer-123", "Network Engineer - IT-Online"),
    ("https://paymentweek.com/tag/multi-agent-ai", "multi-agent AI - Payment Week"),
])
def test_non_article_pages_rejected(rules, url, title):
    desc = "cellular automata multi-agent ai access control authorization rbac genetic algorithm"
    decisions = match_article(title, desc, rules, norm(rules, url))
    assert decisions and all(d["decision"] == "rejected" for d in decisions)


def test_real_articles_in_section_like_paths_kept(rules):
    d = decide(rules, "AI is a workforce multiplier: how multi-agent AI changes supply chains", "", "SF002",
               url="https://www.thehindubusinessline.com/companies/ai-is-a-workforce-multiplier-not-a-reducer/article1.ece")
    assert d["decision"] == "counted"
    d = decide(rules, "CRISPR meets GPT: multi-agent AI supercharges gene editing", "", "SF002",
               url="https://www.genengnews.com/topics/genome-editing/crispr-meets-gpt-to-supercharge-gene-editing")
    assert d["decision"] == "counted"


def test_market_research_and_filings_rejected(rules):
    assert decide(rules, "Multi Agent Systems Market to Reach USD 246 Billion by 2034", "ai", "SF002")["reason"] \
        == "market_research_release"
    assert decide(rules, "VERSES Announces Filing of Quarterly Report on Form 10-Q",
                  "cognitive computing with active inference", "SF016")["reason"] == "corporate_filing"


# --- review item 1: technology-specific rules ----------------------------------------
def test_sf014_holiday_and_finance_planning_rejected(rules):
    for title in ["South Africans Plan More Holidays with AI planning tools for travel",
                  "Three Fintech Firms Launch AI Planning Tools for wealth advisors",
                  "Software upgrade planned for Maui's Automated Planning and Permitting System"]:
        d = decide(rules, title, "", "SF014")
        assert d is None or d["decision"] == "rejected", title


def test_sf014_technical_planning_counted(rules):
    d = decide(rules, "New automated planning system lets robots solve PDDL tasks", "", "SF014")
    assert d["decision"] == "counted"


def test_sf017_court_case_rejected_and_autonomy_counted(rules):
    d = decide(rules, "Bank secures court orders stopping prosecution in assurance case", "", "SF017")
    assert d is None or d["decision"] == "rejected"
    d = decide(rules, "Meta reaches settlement in US child safety case", "", "SF017")
    assert d is None or d["decision"] == "rejected"
    d = decide(rules, "Zoox publishes safety case framework for its driverless robotaxi", "", "SF017")
    assert d["decision"] == "counted"


def test_sf015_physical_vendor_rejected_software_counted(rules):
    d = decide(rules, "Genetec expands its access control software market share", "", "SF015")
    assert d["decision"] == "rejected"
    d = decide(rules, "Role-based access control for AI agents arrives in Kubernetes", "", "SF015")
    assert d["decision"] == "counted"


def test_eligibility_false_positives_from_audit_are_kept(rules):
    # blog post with a short title, interview with "Name, CEO, Company – ..." and a news
    # story whose title mentions "market" are real articles
    d = decide(rules, "Metaphysical Boldness", "a note on cellular automata", "SF001",
               url="https://cjauvin.github.io/posts/metaphysical-boldness")
    assert d["decision"] == "counted"
    d = decide(rules, "Paul Burca, CEO, Assista AI – solutie multiagent AI pentru automatizarea sarcinilor",
               "multiagent ai", "SF002", url="https://www.zfcorporate.ro/business-hi-tech/paul-burca-ceo-assista-ai-1")
    assert d["decision"] == "counted"
    d = decide(rules, "Serko's multi-agent AI tool will connect 'fractured' market – CEO - NBR | Business news & analysis",
               "", "SF002", url="https://www.nbr.co.nz/tech/serkos-multi-agent-ai-tool-will-connect-fractured-market")
    assert d["decision"] == "counted"
