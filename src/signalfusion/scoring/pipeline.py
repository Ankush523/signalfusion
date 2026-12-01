"""Reproducible Steps 15–22, using a frozen three-source integration checkpoint."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import yaml
from pyspark.sql import functions as F, types as T

from signalfusion.io import read_csv, sha256, write_csv, write_json
from signalfusion.matching.dictionary import verify_freeze
from signalfusion.scoring.normalize import fit_bounds, apply_bounds, METRICS
from signalfusion.scoring.tmi import add_tmi, add_three_month_change
from signalfusion.scoring.hype_gap import add_hype_gap
from signalfusion.scoring.rank import rank_emerging
from signalfusion.scoring.lead_lag import analyze
from signalfusion.spark import session
from signalfusion.transform.persist_features import persist_features, write_verified_parquet, read_csv_checkpoint


def load_config(path):
    path = Path(path).resolve()
    root = path.parent.parent
    config = yaml.safe_load(path.read_text())
    config['config_path'] = path
    for key in ['project_config', 'integration_run', 'technology_map', 'dictionary_lock', 'media_run']:
        config[key] = root/config[key]
    config['paths'] = {k: root/v for k, v in config['paths'].items()}
    project = yaml.safe_load(config['project_config'].read_text())
    config['project'] = project
    ref = config['reference_period']
    window = project['historical_window']
    if (ref['start_month'], ref['end_month']) != (window['start_month'], window['end_month']):
        raise ValueError('The initial frozen normalization reference must cover the project window')
    if config['ranking']['as_of_month'] != window['end_month']:
        raise ValueError('Ranking must use the final complete project month')
    if config['normalization'] != {'lower_percentile': 0.05, 'upper_percentile': 0.95, 'quantile_method': 'exact_linear'}:
        raise ValueError('Normalization must use frozen exact global P5/P95 bounds')
    if config['ranking']['minimum_tmi'] != 30 or config['lead_lag']['maximum_lag_months'] != 12:
        raise ValueError('Frozen ranking threshold / lead-lag range changed')
    if ref['interpretation'] != 'retrospective_full_window':
        raise ValueError('Full-window analysis must be described as retrospective')
    return config


def export(frame, path, ordering):
    ordered = frame.orderBy(*ordering)
    write_csv(path, (row.asDict() for row in ordered.toLocalIterator()), ordered.columns)


def run(spark, config, run_name):
    if not run_name or Path(run_name).name != run_name or run_name in ('.', '..'):
        raise ValueError('Invalid analysis run name')
    lock = verify_freeze(config['dictionary_lock'])
    if lock['version'] != config['project']['dictionary_version']:
        raise ValueError('Dictionary/project mismatch')
    output = config['paths']['outputs']/run_name
    output.mkdir(parents=True, exist_ok=False)
    features, storage = persist_features(spark, config['integration_run'], config['paths']['features']/run_name,
                                         output/'features_parquet.json')
    try:
        tech_rows = read_csv(config['technology_map'])
        names = spark.createDataFrame([(r['technology_id'], r['canonical_name']) for r in tech_rows],
                                      'technology_id string, canonical_name string')
        expected_ids = {r['technology_id'] for r in tech_rows}
        if {r.technology_id for r in features.select('technology_id').distinct().collect()} != expected_ids:
            raise ValueError('Feature technology IDs differ from frozen scope')
        if features.groupBy('technology_id', 'month').count().filter('count != 1').limit(1).count():
            raise ValueError('Duplicate feature keys')
        # Persist media Silver/Gold too; raw candidates remain in the v1.4 Bronze snapshot.
        media_source = config['media_run']/'media_monthly.csv'
        integration_manifest = json.loads((config['integration_run']/'run.json').read_text())
        if sha256(media_source) != integration_manifest['sources']['media']['sha256']:
            raise ValueError('Integration does not use the selected media run')
        articles_path = config['media_run']/'media_articles.csv'
        articles = read_csv_checkpoint(spark, articles_path)
        articles = articles.withColumn('month', F.to_date('month')).withColumn('first_seen_at', F.to_timestamp('first_seen_at'))
        articles = articles.withColumn('counted', F.col('counted').cast('boolean')).withColumn('raw_rows', F.col('raw_rows').cast('long'))
        write_json(output/'media_silver_parquet.json', write_verified_parquet(articles, config['paths']['media_silver']/run_name))
        media_columns = ['technology_id', 'month', 'unique_articles', 'distinct_sources', 'media_coverage_status',
                         'incomplete_source_days', 'observed_unique_articles', 'observed_distinct_sources']
        media_gold = features.select(*media_columns).withColumnRenamed('media_coverage_status', 'coverage_status')
        write_json(output/'media_gold_parquet.json', write_verified_parquet(media_gold, config['paths']['media_gold']/run_name))
        ref = config['reference_period']
        fitted = fit_bounds(features, ref['start_month'], ref['end_month'])
        frozen = {'dictionary_version': lock['version'], 'reference_period': ref,
                  'technology_ids': sorted(expected_ids), 'method': 'exact continuous linear percentile of log1p(non-null primary count)',
                  'percentiles': [0.05, 0.95], 'bounds': fitted, 'source_sha256': storage['source_csv_sha256'],
                  'frozen_at': datetime.now(timezone.utc).isoformat(),
                  'null_policy': 'Exclude unknown counts from fitting; retain unknown component scores.',
                  'interpretation': 'Full-window retrospective calibration; not point-in-time forecasting or leakage-free historical prediction.'}
        write_json(output/'normalization_bounds.json', frozen)
        # Apply the persisted bounds, not independently refitted per-technology bounds.
        frozen = json.loads((output/'normalization_bounds.json').read_text())
        normalized = apply_bounds(features, frozen['bounds'])
        scores = add_hype_gap(add_three_month_change(add_tmi(normalized))).join(names, 'technology_id').cache()
        count = scores.count()
        metrics = ['R', 'D', 'M', 'TMI', 'TMI_Change_3M', 'Hype_Gap']
        validation = {'rows': count, 'technology_count': len(expected_ids),
                      'null_counts': {m: scores.filter(F.col(m).isNull()).count() for m in metrics}}
        if count != storage['rows']:
            raise ValueError('Scoring changed feature row cardinality')
        for component, metric in METRICS.items():
            if scores.filter(F.col(component).isNull() != F.col(metric).isNull()).limit(1).count():
                raise ValueError('Normalization changed unknown/known status')
            if scores.filter((F.col(component) < 0) | (F.col(component) > 100)).limit(1).count():
                raise ValueError('Component outside [0,100]')
        export(scores, output/'technology_scores.csv', ['technology_id', 'month'])
        write_json(output/'scores_parquet.json', write_verified_parquet(scores, config['paths']['scores']/run_name))
        ranking, audit = rank_emerging(scores, config['ranking']['as_of_month'], config['ranking']['minimum_tmi'])
        export(ranking, output/'emerging_ranking.csv', ['rank'])
        export(audit, output/'ranking_audit.csv', ['technology_id'])
        curves, best = analyze(scores, config['lead_lag']['maximum_lag_months'], config['lead_lag']['minimum_pairs'])
        curves, best = curves.cache(), best.cache()
        export(curves.join(names, 'technology_id'), output/'lead_lag_correlations.csv', ['technology_id', 'pair', 'lag_months'])
        export(best.join(names, 'technology_id'), output/'lead_lag_summary.csv', ['technology_id', 'pair'])
        validation.update(ranking_eligible_rows=ranking.count(), lead_lag_rows=curves.count(), lead_lag_summary_rows=best.count(),
                          lead_lag_status_counts={r.status:r['count'] for r in best.groupBy('status').count().collect()})
        write_json(output/'validation.json', validation)
        write_json(output/'run.json', {'completed_steps': list(range(15,23)), 'generated_at': datetime.now(timezone.utc).isoformat(),
                   'dictionary_version': lock['version'], 'spark_version': spark.version,
                   'config_sha256': sha256(config['config_path']), 'project_config_sha256': sha256(config['project_config']),
                   'technology_map_sha256': sha256(config['technology_map']),
                   'integration_manifest_sha256': sha256(config['integration_run']/'run.json'),
                   'media_articles_sha256': sha256(articles_path), 'bounds_sha256': sha256(output/'normalization_bounds.json'),
                   'artifacts': {p.name:sha256(p) for p in sorted(output.glob('*.csv'))},
                   'validation': validation, 'next_step': 23,
                   'limitations': ['Assistant matching review; independent team validation remains.',
                       'Retrospective full-window technology selection, current repository metadata, and global calibration.',
                       'Pairwise deletion of unknown source observations; no interpolation or zero imputation.',
                       'Only 24 months; searching 13 lags is exploratory and not significance-tested or causal.',
                       'Constant series have undefined correlations; zero media matches do not prove absence of coverage.',
                       'Lead-lag results require joint inspection with monthly time-series plots.']})
        curves.unpersist(); best.unpersist(); scores.unpersist()
        return output
    finally:
        features.unpersist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='config/analytics.yml')
    parser.add_argument('--run', required=True)
    args = parser.parse_args()
    config = load_config(args.config)
    spark = session(config)
    spark.sparkContext.setLogLevel('ERROR')
    try:
        print(run(spark, config, args.run))
    finally:
        spark.stop()


if __name__ == '__main__':
    main()
