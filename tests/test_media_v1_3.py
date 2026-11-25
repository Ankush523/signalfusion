"""Tests for the third Step 13 review fixes (media rules v1.3)."""
from pathlib import Path

import pytest

from signalfusion.matching.media import load_rules, match_article, normalize_url
from signalfusion.transform.media_monthly_v1_1 import build_articles

ROOT = Path(__file__).resolve().parent.parent
ALIASES = ROOT / "outputs/handoff/rahul/gdelt_aliases_v1.csv"
RULES = ROOT / "config/media_rules_v1.3.yml"
URL = "https://example.com/news/2026/01/01/story-1"


@pytest.fixture(scope="module")
def rules():
    return load_rules(ALIASES, RULES)


def sf015(rules, title, desc=""):
    out = {d["technology_id"]: d for d in match_article(title, desc, rules, normalize_url(URL))}
    return out.get("SF015")


# Software articles wrongly rejected by v1.2 single-word exclusions
@pytest.mark.parametrize("title,desc", [
    ("Descope introduces Agentic Identity Hub 2.0 for managing AI agents",
     "Access control, credentials and authorization for AI agents"),
    ("Okta unveils blueprint to lock down AI agents at work", "access control and permissions for agentic AI"),
    ("AWS Secrets Manager Terraform: Least-Privilege Access", "access control lock IAM policy"),
    ("Latest Firewall Vulnerability Reinforces Need for Post-Breach Privileged Access Control",
     "perimeter defenses fail; privileged access"),
    ("Data exposed by over 30K Postman Workspace instances", "credentials exposed; access control and API keys"),
])
def test_software_access_control_not_rejected(rules, title, desc):
    assert sf015(rules, title, desc)["decision"] == "counted"


# Physical access control still rejected (phrases, not single generic words)
@pytest.mark.parametrize("title,desc", [
    ("Aperio-Rhombus Integration Brings Wireless Access Control to More Doors", "wireless locks, permissions via api"),
    ("dormakaba reports integrator adoption of E-Plex electronic lock", "access control with permissions"),
    ("Spintly launches employee badge in Apple Wallet for seamless access control", "physical access with saas"),
    ("Genetec enhances Security Center SaaS access control", "saas permissions"),
])
def test_physical_access_control_still_rejected(rules, title, desc):
    d = sf015(rules, title, desc)
    assert d["decision"] == "rejected" and d["reason"] == "physical_access_control"


def test_sf014_business_and_media_planning_rejected(rules):
    for title, desc in [("Media agencies test AI planning agents", "AI agents for media agencies and brands"),
                        ("Oracle announces AI planning engine and semantic layer", "business data what-if agents")]:
        out = {d["technology_id"]: d for d in match_article(title, desc, rules, normalize_url(URL))}
        assert out["SF014"]["decision"] == "rejected"


def test_review_overrides_loaded_and_applied(rules):
    assert rules["overrides"][("SF016", "cointelegraph.com/opinion/scaling-ai-makes-riskier")]["decision"] == "rejected"
    candidates = [{"gdelt_seen_at": "2026-03-01T00:00:00Z",
                   "url": "https://cointelegraph.com/opinion/scaling-ai-makes-riskier", "source": "cointelegraph.com",
                   "title": "Scaling AI Makes It Riskier",
                   "description": "Neurosymbolic reasoning and decentralized cognitive systems deliver reliable intelligence"}]
    sub = dict(rules, overrides={k: v for k, v in rules["overrides"].items() if k[0] == "SF016"})
    articles, audit = build_articles(candidates, sub, ["2026-03-01"])
    art = next(a for a in articles if a["technology_id"] == "SF016")
    assert art["counted"] == "false" and art["reasons"] == "manual_review" and art["review_note"]
    assert audit[-1]["reason"] == "manual_review"


def test_override_for_unknown_record_fails(rules):
    bad = dict(rules, overrides={("SF001", "nowhere.example/x"): {"decision": "rejected", "reason": "x"}})
    with pytest.raises(ValueError):
        build_articles([], bad, ["2026-03-01"])


def test_venue_access_control_rejected(rules):
    d = sf015(rules, "GFA fines Bibiani Gold Stars over CEO's misconduct",
              "breaching matchday accreditation and access control rules; entered the inner perimeter without authorisation")
    assert d["decision"] == "rejected" and d["reason"] == "physical_access_control"
