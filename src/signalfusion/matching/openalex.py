"""Research aliases are descriptive phrases; GitHub project names are excluded."""
from signalfusion.matching.github import contains


def reconstruct_abstract(index):
    if not index:
        return "", "missing"
    positions = {}
    try:
        for word, offsets in index.items():
            for offset in offsets:
                if not isinstance(offset, int) or offset < 0 or offset in positions:
                    return "", "invalid_inverted_index"
                positions[offset] = word
    except (TypeError, AttributeError):
        return "", "invalid_inverted_index"
    return " ".join(positions[key] for key in sorted(positions)), "available"


def match_work(title, abstract, aliases):
    matched = []
    fields = set()
    for row in aliases:
        if row["approved"] != "yes":
            continue
        hits = [name for name, value in [("title", title), ("abstract", abstract)] if contains(value, row["alias"])]
        context = [term.strip() for term in row.get('context_terms', '').split(';') if term.strip()]
        # Ambiguous/multilingual expansions require separate contextual evidence.
        if hits and (not context or any(contains(title + ' ' + abstract, term) for term in context)):
            matched.append(row["alias"])
            fields.update(hits)
    return sorted(set(matched)), sorted(fields)
