"""Auditable token-phrase matching against repository metadata only."""
import unicodedata

from signalfusion.io import read_csv


def normalize(value):
    text = unicodedata.normalize("NFKC", value or "").casefold()
    return " ".join("".join(c if c.isalnum() else " " for c in text).split())


def contains(text, phrase):
    text, phrase = normalize(text), normalize(phrase)
    return bool(phrase) and f" {phrase} " in f" {text} "


def load_aliases(path, proposed=False):
    aliases = []
    names = {}
    for row in read_csv(path):
        if row["source_scope"] not in ("all", "github"):
            continue
        if row["approved"].lower() != "yes" and not (proposed and row["approved"].lower() == "pending"):
            continue
        if not row["technology_id"] or not normalize(row["alias"]):
            raise ValueError("Aliases require a technology ID and nonempty phrase")
        old = names.setdefault(row["technology_id"], row["canonical_name"])
        if old != row["canonical_name"]:
            raise ValueError("Conflicting canonical names for one technology ID")
        aliases.append(row)
    if not aliases:
        raise ValueError("No approved aliases. Review config/technology_dictionary.csv first.")
    return aliases


def match_repository(repo, aliases):
    fields = {"name": repo.get("name", ""), "description": repo.get("description") or ""}
    # Match each topic separately so a phrase cannot span unrelated topics.
    fields.update({f"topic:{i}": topic for i, topic in enumerate(repo.get("topics") or [])})
    context = " ".join(fields.values())
    matches = []
    for alias in aliases:
        matched = [key for key, value in fields.items() if contains(value, alias["alias"])]
        if not matched:
            continue
        terms = [t.strip() for t in alias.get("context_terms", "").split(";") if t.strip()]
        status = "candidate" if not terms or any(contains(context, term) for term in terms) else "ambiguous"
        matches.append({"technology_id": alias["technology_id"], "canonical_name": alias["canonical_name"],
                        "matched_alias": alias["alias"], "matched_fields": ";".join(matched), "match_status": status})
    return matches
