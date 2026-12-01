"""Freeze the exact GDELT build inputs, including a replayable config tree."""
import shutil
from pathlib import Path

import yaml

from signalfusion.ingest.gdelt import build, load_aliases, load_media_config
from signalfusion.io import sha256, write_json


def freeze_inputs(config, candidates, daily_coverage, run_name):
    if Path(run_name).name != run_name or run_name in ('', '.', '..'):
        raise ValueError('Run name must be a single directory name')
    destination = config['paths'].get('bronze', config['root']/'data/bronze/gdelt') / run_name
    rules_path = config['root']/config['media_rules']
    rules = yaml.safe_load(rules_path.read_text())
    sources = {'config': config['config_path'], 'aliases': config['aliases'],
               'technology_reference': config['technology_reference'], 'template': config['template'],
               'media_rules': rules_path, 'candidates': Path(candidates), 'daily_coverage': Path(daily_coverage)}
    if rules.get('review_overrides'):
        sources['review_overrides'] = config['root']/rules['review_overrides']
    if rules.get('publisher_dates'):
        sources['publisher_dates'] = config['root']/rules['publisher_dates']
    # Validate paths before creating a snapshot. No processed exports substitute for raw data.
    for name, source in sources.items():
        if not source.is_file():
            raise ValueError(f'Missing media input {name}: {source}')
        if name not in ('candidates', 'daily_coverage'):
            source.relative_to(config['root'])
    destination.mkdir(parents=True, exist_ok=False)
    records = {}
    for name, source in sources.items():
        relative = (Path('raw')/(name+'.csv') if name in ('candidates', 'daily_coverage') else
                    Path('repository')/source.relative_to(config['root']))
        target = destination/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = sha256(source)
        shutil.copyfile(source, target)
        if sha256(target) != digest or sha256(source) != digest:
            raise ValueError(f'Media input changed during snapshot: {name}')
        records[name] = {'path': str(relative), 'sha256': digest,
                         'original_path': str(source.resolve())}
    frozen = load_media_config(destination/records['config']['path'])
    frozen['paths']['outputs'] = config['paths']['outputs']
    query = destination/'query.sql'
    query.write_text(build(frozen, load_aliases(frozen['aliases'])))
    records['generated_query'] = {'path': query.name, 'sha256': sha256(query)}
    manifest = destination/'inputs.json'
    write_json(manifest, {'inputs': records,
                         'query_provenance': 'Generated expected extraction SQL; not evidence of a BigQuery execution.'})
    return frozen, verify_inputs(manifest), manifest


def verify_inputs(manifest):
    """Reject missing or modified raw data, configuration, and reviewed decisions."""
    import json
    manifest = Path(manifest).resolve()
    records = json.loads(manifest.read_text())['inputs']
    for name, record in records.items():
        path = manifest.parent/record['path']
        if not path.is_file() or sha256(path) != record['sha256']:
            raise ValueError(f'Media snapshot checksum mismatch: {name}')
        record['archived_path'] = record['path']
        record['path'] = str(path)
    return records
