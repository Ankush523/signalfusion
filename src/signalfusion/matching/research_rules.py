"""Versioned scope/genre adjudication over preserved OpenAlex title/abstract evidence."""
from pathlib import Path
import re
import yaml
from signalfusion.io import read_csv
from signalfusion.matching.github import contains
from signalfusion.matching.openalex import match_work


def load_rules(path):
    path=Path(path).resolve();rules=yaml.safe_load(path.read_text())
    overrides={}
    for r in read_csv(path.parent.parent/rules['review_overrides']):
        key=(r['technology_id'],r['work_id'])
        if key in overrides:raise ValueError('Duplicate research review override')
        if r['decision'] not in ['excluded','quarantined']:raise ValueError('Invalid research review decision')
        if not r['reason'] or not r['evidence']:raise ValueError('Research review needs rationale/evidence')
        overrides[key]=r
    return dict(rules,overrides=overrides,genre_regexes=[re.compile(p,re.I) for p in rules.get('genre_patterns',[])])


def classify(technology_id,work_id,title,abstract,aliases,rules):
    matches,fields=match_work(title,abstract,aliases)
    override=rules.get('overrides',{}).get((technology_id,work_id))
    if override:
        return matches,fields,override['decision']+'_'+override['reason'],override['evidence']
    text=title+' '+abstract
    if any(p.search(text) for p in rules.get('genre_regexes',[])):
        return matches,fields,'quarantined_non_research_genre','Available text explicitly identifies presentation/talk/workshop documents.'
    if not matches:return matches,fields,'no_approved_alias_in_available_text',''
    if not abstract and set(matches) <= set(rules.get('require_abstract_for_aliases', [])):
        return matches,fields,'quarantined_missing_architecture_evidence','Contextual architecture expansion needs an abstract supporting an operational system.'
    scope=rules.get('scope_evidence',{}).get(technology_id)
    gated = scope and (not scope.get('only_aliases') or set(matches) <= set(scope['only_aliases']))
    if gated and not any(contains(text,term) for term in scope['any_terms']):
        return matches,fields,'quarantined_'+scope['reason'],'No required physical-materials/tooling evidence in saved text.'
    return matches,fields,'matched',''
