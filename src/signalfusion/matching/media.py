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

SEP = r"[\s\-_]+"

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
def normalize_url(url):
    """Normalize in explicit steps; returns '' for unusable input.

    1. strip whitespace; lowercase scheme and host only (paths can be case-sensitive);
    2. drop www./m./amp./mobile. host prefixes and any port 80/443;
    3. drop the fragment;
    4. remove known tracking parameters, keep every other parameter (article IDs),
       sorted for stability;
    5. remove a trailing /amp or /amp.html path segment;
    6. remove trailing slashes last (after parameters are gone).
    The scheme is dropped so http/https duplicates merge.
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
    query = urlencode(sorted(params))
    path = re.sub(r"/amp(\.html)?/?$", "", parts.path or "")
    path = path.rstrip("/")
    return urlunsplit(("", host, path, query, "")).lstrip("/")


# ------------------------------------------------------------------ matching
def phrase_regex(phrase):
    words = [w for w in re.split(r"[\s\-_]+", phrase.lower().strip()) if w]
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
    alias_ctx = {k.lower(): list(v) for k, v in (rules.get("alias_context") or {}).items()}
    aliases = []
    for row in rows:
        tech, alias = row["technology_id"].strip(), row["alias"].strip().lower()
        base = [t.strip() for t in (row.get("context_terms") or "").split(";") if t.strip()]
        terms = base + (additions.get(tech, []) if base else []) + alias_ctx.get(alias, [])
        aliases.append({
            "technology_id": tech, "alias": alias,
            "alias_re": re.compile(phrase_regex(alias)),
            "context_re": terms_regex(terms),
        })
    exclusions = {
        tech: {"reason": spec["reason"], "re": terms_regex(spec["terms"])}
        for tech, spec in (rules.get("exclusions") or {}).items()
    }
    non_article = [re.compile(p, re.IGNORECASE) for p in rules.get("non_article_title_patterns") or []]
    return {"version": rules["version"], "aliases": aliases, "exclusions": exclusions,
            "non_article": non_article,
            "context_outside_alias": bool(rules.get("context_outside_alias", True))}


def match_article(title, description, rules):
    """Return one decision per technology whose alias occurs in title/description.

    decision is 'counted' or 'rejected'; reason explains rejections.
    """
    title, description = clean_text(title), clean_text(description)
    text = f"{title} \n {description}".lower()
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
    non_article = any(p.search(title) for p in rules["non_article"])
    for tech, entry in sorted(by_tech.items()):
        reason = ""
        if non_article:
            reason = "non_article_page"
        elif not entry["context_ok"]:
            reason = "context_within_alias_only" if entry["context_inside_only"] else "missing_context"
        else:
            excl = rules["exclusions"].get(tech)
            if excl and excl["re"] and excl["re"].search(text):
                reason = excl["reason"]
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
