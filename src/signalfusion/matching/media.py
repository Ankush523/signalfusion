"""Media (GDELT) article matching, URL normalization and coverage — v1.1.

All rules are deterministic and configurable:
- eligibility text = headline + description only (URLs never match);
- frozen dictionary v1.0.0 aliases plus the versioned overlay
  `config/media_rules_v1.1.yml` (context additions, alias context, exclusions);
- URL normalization in explicit steps that keep article-identifying query
  parameters and remove only known tracking parameters;
- day-level source coverage: a month is complete only if every calendar day is.
"""
import calendar
import csv
import html
import re
import statistics
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import yaml

from signalfusion.matching.github import normalize
from signalfusion.io import read_csv

SEP = r"\s+"
TEXT_NORMALIZATION_VERSION = 'nfkc-casefold-alphanumeric-v1'

TRACKING_PARAMS = {
    "fbclid", "gclid", "dclid", "msclkid", "yclid", "igshid", "mc_cid", "mc_eid",
    "ref", "ref_src", "referrer", "src", "cmpid", "cmp", "ocid", "taid", "smid",
    "sr_share", "guccounter", "guce_referrer", "guce_referrer_sig", "share",
    "amp", "outputtype", "output", "rss", "feed", "partner", "spm", "at_medium",
    "at_campaign", "at_custom1", "at_custom2", "at_custom3", "at_custom4",
}
TRACKING_PREFIXES = ("utm_", "pk_", "hsa_", "_hs", "mkt_")
HOST_PREFIXES = re.compile(r"^(www\d*|m|amp|mobile)\.")


# --------------------------------------------------------------------- URLs
def normalize_url(url, publisher_rules=None):
    """Normalize in explicit steps; returns '' for unusable input.

    1. strip whitespace; lowercase scheme and host only (paths can be case-sensitive);
    2. drop www./m./amp./mobile. host prefixes and any port 80/443;
    3. drop the fragment;
    4. remove known tracking parameters, keep every other parameter (article IDs),
       sorted for stability;
    5. remove a trailing /amp or /amp.html path segment;
    6. remove trailing slashes last (after parameters are gone).
    The scheme is dropped so http/https duplicates merge.
    7. publisher-specific rules (``publisher_rules[host]``), each verified on observed
       duplicates: ``drop_params`` and ``lowercase_param_names``.
    """
    if not isinstance(url, str) or not url.strip():
        return ""
    parts = urlsplit(url.strip())
    host = HOST_PREFIXES.sub("", (parts.hostname or "").lower())
    if parts.port and parts.port not in (80, 443):
        host = f"{host}:{parts.port}"
    params = [
        (k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if k.lower() not in TRACKING_PARAMS and not k.lower().startswith(TRACKING_PREFIXES)
    ]
    rule = (publisher_rules or {}).get(host) or {}
    if rule.get("lowercase_param_names"):
        params = [(k.lower(), v) for k, v in params]
    drop = {p.lower() for p in rule.get("drop_params", [])}
    if drop:
        params = [(k, v) for k, v in params if k.lower() not in drop]
    query = urlencode(sorted(params))
    path = re.sub(r"/amp(\.html)?/?$", "", parts.path or "")
    path = path.rstrip("/")
    return urlunsplit(("", host, path, query, "")).lstrip("/")


# ------------------------------------------------------------------ matching
def phrase_regex(phrase):
    words = normalize(phrase).split()
    if not words:
        raise ValueError('empty media phrase')
    return r"\b" + SEP.join(re.escape(w) for w in words) + r"\b"


def terms_regex(terms):
    terms = [t for t in terms if t and t.strip()]
    if not terms:
        return None
    return re.compile(r"\b(" + "|".join(phrase_regex(t)[2:-2] for t in sorted(set(terms))) + r")\b")


def clean_text(value):
    text = html.unescape(value or "")
    return re.sub(r"\s+", " ", text).strip()


def load_rules(alias_path, rules_path):
    rules = yaml.safe_load(Path(rules_path).read_text())
    with Path(alias_path).open(newline="", encoding="utf-8-sig") as stream:
        rows = [r for r in csv.DictReader(stream) if r["approved"].strip().lower() == "yes"]
    additions = {k: list(v) for k, v in (rules.get("context_additions") or {}).items()}
    overrides = {k: list(v) for k, v in (rules.get("context_overrides") or {}).items()}
    alias_ctx = {k.lower(): list(v) for k, v in (rules.get("alias_context") or {}).items()}
    aliases = []
    for row in rows:
        tech, alias = row["technology_id"].strip(), row["alias"].strip().lower()
        base = [t.strip() for t in (row.get("context_terms") or "").split(";") if t.strip()]
        if tech in overrides:
            base = overrides[tech]
        terms = base + (additions.get(tech, []) if base else []) + alias_ctx.get(alias, [])
        aliases.append({
            "technology_id": tech, "alias": alias,
            "alias_re": re.compile(phrase_regex(alias)),
            "context_re": terms_regex(terms),
        })
    exclusions = {}
    for key, spec in (rules.get("exclusions") or {}).items():
        tech = spec.get("technology_id", key)
        exclusions.setdefault(tech, []).append({"reason": spec["reason"], "re": terms_regex(spec["terms"])})
    non_article = [re.compile(p, re.IGNORECASE) for p in rules.get("non_article_title_patterns") or []]
    elig = rules.get("article_eligibility") or {}
    eligibility = {
        "normalized_url_patterns": [re.compile(p, re.IGNORECASE) for p in elig.get('normalized_url_patterns', [])],
        "domains": (elig.get("non_news_domains") or {}).get("reason", "non_article_page"),
        "domain_set": {d.lower() for d in (elig.get("non_news_domains") or {}).get("domains", [])},
        "paths": [re.compile(p, re.IGNORECASE) for p in (elig.get("url_paths") or {}).get("patterns", [])],
        "path_reason": (elig.get("url_paths") or {}).get("reason", "non_article_page"),
        "titles": [(t["reason"], [re.compile(p, re.IGNORECASE) for p in t["patterns"]])
                   for t in elig.get("titles") or []],
        "section": elig.get("section_pages"),
    }
    overrides = {}
    if rules.get("review_overrides"):
        root = Path(rules_path).resolve().parent.parent
        with (root / rules["review_overrides"]).open(newline="", encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                if row["decision"] not in ("counted", "rejected", "quarantined"):
                    raise ValueError(f"bad override decision: {row}")
                overrides[(row["technology_id"], row["url_norm"])] = row
    publisher_dates = {}
    if rules.get('publisher_dates'):
        root = Path(rules_path).resolve().parent.parent
        for row in read_csv(root/rules['publisher_dates']):
            publisher_dates[normalize_url(row['url'],rules.get('publisher_url_rules'))] = row
    return {"version": rules["version"], "aliases": aliases, "exclusions": exclusions,
            "non_article": non_article, "eligibility": eligibility, "overrides": overrides,
            "publisher_rules": {k.lower(): v for k, v in (rules.get("publisher_url_rules") or {}).items()},
            "scope_requirements": rules.get('scope_requirements', {}),
            "temporal_eligibility": bool(rules.get('temporal_eligibility', False)),
            "mandatory_article_eligibility": bool(rules.get('mandatory_article_eligibility', False)),
            "publisher_dates": publisher_dates,
            "context_outside_alias": bool(rules.get("context_outside_alias", True))}


def article_ineligibility(url_norm, title, rules):
    """Return a reason when the page is not a news article, else ''."""
    e = rules.get("eligibility") or {}
    title = clean_text(title)
    host, _, rest = (url_norm or "").partition("/")
    path = "/" + rest.split("?", 1)[0]
    if any(p.search(url_norm) for p in e.get('normalized_url_patterns', [])):
        return 'non_article_aggregation_page'
    if host in e.get("domain_set", set()) or any(host.endswith("." + d) for d in e.get("domain_set", set())):
        return e["domains"]
    for p in e.get("paths", []):
        if p.search(path):
            return e["path_reason"]
    for reason, patterns in e.get("titles", []):
        if any(p.search(title) for p in patterns):
            return reason
    sec = e.get("section")
    if sec:
        segments = [s for s in path.split("/") if s]
        last_tokens = len([t for t in re.split(r"[-_.]+", segments[-1]) if t]) if segments else 0
        if (len(title.split()) <= sec["max_title_words"] and len(segments) <= sec["max_path_segments"]
                and last_tokens <= sec.get("max_last_segment_tokens", 99)
                and not any(ch.isdigit() for ch in path)):
            return sec["reason"]
    return ""


def match_article(title, description, rules, url_norm=""):
    """Return one decision per technology whose alias occurs in title/description.

    decision is 'counted' or 'rejected'; reason explains rejections.
    """
    title, description = clean_text(title), clean_text(description)
    text = normalize(f"{title} \n {description}")
    by_tech = {}
    for a in rules["aliases"]:
        if not a["alias_re"].search(text):
            continue
        entry = by_tech.setdefault(a["technology_id"], {"aliases": set(), "context_ok": False,
                                                         "context_inside_only": False})
        entry["aliases"].add(a["alias"])
        if a["context_re"] is None:
            entry["context_ok"] = True
            continue
        outside = a["alias_re"].sub(" ", text) if rules["context_outside_alias"] else text
        if a["context_re"].search(outside):
            entry["context_ok"] = True
        elif a["context_re"].search(text):
            entry["context_inside_only"] = True
    decisions = []
    page_reason = ("non_article_page" if any(p.search(title) for p in rules["non_article"]) else
                   article_ineligibility(url_norm, title, rules) if by_tech else "")
    for tech, entry in sorted(by_tech.items()):
        reason = ""
        if page_reason:
            reason = page_reason
        elif not entry["context_ok"]:
            reason = "context_within_alias_only" if entry["context_inside_only"] else "missing_context"
        else:
            for excl in rules["exclusions"].get(tech, []):
                if excl["re"] and excl["re"].search(text):
                    reason = excl["reason"]
                    break
        scope = rules.get('scope_requirements', {}).get(tech)
        if not reason and scope and not any(re.search(phrase_regex(term), text) for term in scope['any_terms']):
            reason = scope['reason']
        decisions.append({"technology_id": tech, "matched_aliases": ";".join(sorted(entry["aliases"])),
                          "decision": "rejected" if reason else "counted", "reason": reason})
    return decisions


# ------------------------------------------------------------------ coverage
def month_days(month):
    y, m = int(month[:4]), int(month[5:7])
    return [f"{y:04d}-{m:02d}-{d:02d}" for d in range(1, calendar.monthrange(y, m)[1] + 1)]


def coverage_by_month(months, daily_rows, min_ratio):
    """daily_rows: iterable of {'day': 'YYYY-MM-DD', 'gal_rows': int}."""
    volume = {r["day"]: int(r["gal_rows"]) for r in daily_rows}
    window_days = [d for m in months for d in month_days(m)]
    observed = [volume[d] for d in window_days if volume.get(d)]
    median = statistics.median(observed) if observed else 0
    out = []
    for m in months:
        days = month_days(m)
        missing = [d for d in days if not volume.get(d)]
        low = [d for d in days if volume.get(d) and median and volume[d] < min_ratio * median]
        incomplete = sorted(missing + low)
        out.append({
            "month": m, "calendar_days": len(days), "days_with_data": len(days) - len(missing),
            "low_volume_days": len(low), "incomplete_source_days": len(incomplete),
            "incomplete_days_list": ";".join(incomplete),
            "gal_rows": sum(volume.get(d, 0) for d in days),
            "coverage_status": "complete" if not incomplete else "incomplete_source",
        })
    return out
