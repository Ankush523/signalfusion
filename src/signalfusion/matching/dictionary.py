"""Validate the frozen, source-scoped dictionary and its derived inputs."""
import json
from pathlib import Path

from signalfusion.io import read_csv,sha256


def verify_freeze(lock_path):
    lock_path=Path(lock_path);root=lock_path.parent
    lock=json.loads(lock_path.read_text())
    for name,digest in lock['files'].items():
        if sha256(root/name)!=digest:raise ValueError(f'Frozen dictionary input changed: {name}')
        version=root/'dictionary_versions'/('v'+lock['version'])/name
        if sha256(version)!=digest:raise ValueError('Frozen version checksum mismatch')
    rows=read_csv(root/'technology_dictionary.csv')
    keys=[(r['technology_id'],r['alias'],r['source_scope']) for r in rows]
    if len(keys)!=len(set(keys)):raise ValueError('Duplicate source-scoped aliases')
    names={}
    for row in rows:
        if row['approved'] not in ('yes','no'):raise ValueError('Unreviewed alias in frozen dictionary')
        if names.setdefault(row['technology_id'],row['canonical_name'])!=row['canonical_name']:raise ValueError('Conflicting canonical names')
    techs=read_csv(root/'openalex_technology_map.csv')
    if len(techs)!=lock['technology_count'] or any(int(t['source_rank'])>50 for t in techs):raise ValueError('Technology scope is not strictly from Top 50')
    if set(names)!={t['technology_id'] for t in techs}:raise ValueError('Dictionary/technology scope mismatch')
    research={(r['technology_id'],r['alias']) for r in read_csv(root/'research_aliases.csv') if r['approved']=='yes'}
    frozen={(r['technology_id'],r['alias']) for r in rows if r['source_scope']=='openalex' and r['approved']=='yes'}
    if research!=frozen:raise ValueError('Research aliases differ from frozen source scope')
    research_context={(r['technology_id'],r['alias']):r.get('context_terms','') for r in read_csv(root/'research_aliases.csv') if r['approved']=='yes'}
    for r in rows:
        if r['source_scope']=='openalex' and r['approved']=='yes' and r.get('context_terms','')!=research_context[r['technology_id'],r['alias']]:
            raise ValueError('Research context requirements differ from frozen dictionary')
    return lock
