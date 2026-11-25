"""Normalization at acquisition/matching, and immutable raw-input replay."""
from pathlib import Path

import pytest

from signalfusion.ingest.gdelt import build_sql_gal_candidates, load_aliases, load_media_config
from signalfusion.matching.media import load_rules, match_article

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize('alias', ['multi-agent', 'multi‑agent', 'multi–agent', 'multi—agent',
                                   'multi/agent', 'multi_agent', 'ＭＵＬＴＩ－ＡＧＥＮＴ'])
def test_unicode_and_punctuation_are_equivalent_for_media(alias):
    rules = load_rules(ROOT/'outputs/handoff/rahul/gdelt_aliases_v1.csv', ROOT/'config/media_rules_v1.3.yml')
    decisions = match_article(alias + ' AI orchestration arrives', '', rules, 'example.com/news/story-123')
    assert next(d for d in decisions if d['technology_id'] == 'SF002')['decision'] == 'counted'
    assert not match_article('premulti‑agentic AI orchestration', '', rules, 'example.com/news/story-123')


def test_sql_candidate_filter_normalizes_before_alias_matching():
    config = load_media_config(ROOT/'config/media_v1_3.yml')
    sql = build_sql_gal_candidates(config, load_aliases(config['aliases']))
    assert 'NORMALIZE_AND_CASEFOLD' in sql and 'NFKC' in sql
    assert r'[^\p{L}\p{N}]+' in sql
    assert r'\bmulti\s+agent\b' in sql
    assert "LOWER(CONCAT(IFNULL(title, '')" not in sql


def test_raw_snapshot_replays_after_original_inputs_change_and_detects_tampering(tmp_path):
    import json
    import yaml
    from signalfusion.io import write_csv, sha256
    from signalfusion.ingest.media_snapshot import verify_inputs
    from signalfusion.transform.media_monthly_v1_1 import run
    conf = tmp_path/'config'
    conf.mkdir()
    write_csv(conf/'aliases.csv', [{'technology_id': 'SF002', 'alias': 'multi agent',
              'approved': 'yes', 'context_terms': 'ai'}], ['technology_id', 'alias', 'approved', 'context_terms'])
    write_csv(conf/'reference.csv', [{'technology_id': 'SF002'}], ['technology_id'])
    write_csv(conf/'template.csv', [{'technology_id': 'SF002', 'month': '2025-01-01'}], ['technology_id', 'month'])
    url = 'example.com/news/story-123'
    override = {'technology_id': 'SF002', 'url_norm': url, 'decision': 'counted', 'reason': 'reviewed test fixture'}
    write_csv(conf/'overrides.csv', [override], list(override))
    (conf/'rules.yml').write_text(yaml.safe_dump({'version': 'test', 'review_overrides': 'config/overrides.csv'}))
    config = {'start_month': '2025-01-01', 'end_month': '2025-01-01', 'dictionary_version': 'test',
              'aliases': 'config/aliases.csv', 'technology_reference': 'config/reference.csv',
              'template': 'config/template.csv', 'media_rules': 'config/rules.yml',
              'bigquery': {'project': 'p', 'dataset': 'd', 'source_table': 's.t.u', 'mode': 'gal_candidates',
                           'tables': {'articles': 'a', 'coverage': 'c'}},
              'coverage': {'min_daily_volume_ratio': 0.5},
              'paths': {'outputs': 'outputs/media', 'bronze': 'data/bronze/gdelt'}}
    config_path = conf/'media.yml'
    config_path.write_text(yaml.safe_dump(config))
    candidates = tmp_path/'candidates.csv'
    candidate = {'gdelt_seen_at': '2025-01-03T00:00:00Z', 'url': 'https://'+url,
                 'source': 'example.com', 'title': 'Multi‑agent AI orchestration arrives', 'description': ''}
    write_csv(candidates, [candidate], list(candidate))
    daily = tmp_path/'daily.csv'
    write_csv(daily, [{'day': f'2025-01-{d:02}', 'gal_rows': 100} for d in range(1, 32)], ['day', 'gal_rows'])
    output = run(load_media_config(config_path), candidates, daily, 'fixture')
    manifest = json.loads((output/'run.json').read_text())
    assert manifest['counted_articles'] == 1
    assert manifest['inputs']['review_overrides']['sha256'] == sha256(conf/'overrides.csv')
    frozen_inputs = verify_inputs(manifest['input_manifest'])
    stored = json.loads(Path(manifest['input_manifest']).read_text())['inputs']
    assert all(not Path(record['path']).is_absolute() for record in stored.values())
    assert frozen_inputs['candidates']['sha256'] == sha256(candidates)
    assert frozen_inputs['daily_coverage']['sha256'] == sha256(daily)
    # Original data/rules can disappear; replay uses only archived bytes.
    candidates.unlink()
    daily.unlink()
    (conf/'overrides.csv').write_text('modified original')
    replay = run(load_media_config(frozen_inputs['config']['path']),
                 frozen_inputs['candidates']['path'], frozen_inputs['daily_coverage']['path'], 'replay')
    assert (output/'media_monthly.csv').read_bytes() == (replay/'media_monthly.csv').read_bytes()
    assert (output/'media_articles.csv').read_bytes() == (replay/'media_articles.csv').read_bytes()
    with pytest.raises(ValueError, match='already exists'):
        run(load_media_config(config_path), tmp_path/'missing.csv', tmp_path/'missing.csv', 'fixture')
    Path(frozen_inputs['review_overrides']['path']).write_text('tampered snapshot')
    with pytest.raises(ValueError, match='checksum mismatch: review_overrides'):
        verify_inputs(manifest['input_manifest'])
