"""Step 14: validate and join monthly sources in Spark; retain coverage unknowns.

The CSV checkpoint makes this step reviewable. Parquet persistence is Step 15.
"""
import argparse
from datetime import date, datetime, timezone
from functools import reduce
from pathlib import Path

import yaml
from pyspark.sql import functions as F

from signalfusion.config import months
from signalfusion.io import read_csv, sha256, write_csv, write_json
from signalfusion.matching.dictionary import verify_freeze
from signalfusion.spark import session

KEYS = ['technology_id', 'month']


def load_integration_config(path):
    path = Path(path).resolve()
    root = path.parent.parent
    config = yaml.safe_load(path.read_text())
    config['config_path'] = path
    for key in ('project_config', 'dictionary_lock', 'technology_map'):
        config[key] = root / config[key]
    project = yaml.safe_load(config['project_config'].read_text())
    config['window'] = project['historical_window']
    window = config['window']
    if any(date.fromisoformat(window[k]).day != 1 for k in ('start_month', 'end_month')):
        raise ValueError('Project window endpoints must be month starts')
    dates = list(months(window['start_month'], window['end_month']))
    if (not dates or any(day[8:] != '01' for day in dates)
            or len(dates) != window['complete_months']
            or dates[-1] >= datetime.now(timezone.utc).strftime('%Y-%m-01')):
        raise ValueError('Invalid complete-month project window')
    config['dictionary_version'] = project['dictionary_version']
    if set(config['sources']) != {'research', 'developer', 'media'}:
        raise ValueError('Integration requires research, developer, and media sources')
    for source in config['sources'].values():
        source['path'] = root / source['path']
    config['paths'] = {k: root / v for k, v in config['paths'].items()}
    return config


def build_calendar(spark, technology_ids, start, end):
    ids = list(technology_ids)
    if not ids or len(ids) != len(set(ids)) or any(not t for t in ids):
        raise ValueError('Technology IDs must be nonempty and unique')
    technologies = spark.createDataFrame([(t,) for t in sorted(ids)], 'technology_id string')
    dates = spark.createDataFrame([(m,) for m in months(start, end)], 'month string')
    return technologies.crossJoin(dates.withColumn('month', F.to_date('month')))


def _reject(frame, message):
    examples = frame.limit(3).collect()
    if examples:
        raise ValueError(f'{message}: {examples}')


def prepare_source(spark, name, spec, calendar):
    """Reject malformed/duplicate/missing keys rather than zero-filling unknown data."""
    raw = spark.read.option('header', True).option('mode', 'FAILFAST').csv(str(spec['path']))
    required = set(KEYS + spec['metrics'])
    if name != 'research':
        required.add('coverage_status')
    if len(raw.columns) != len(set(raw.columns)) or not required.issubset(raw.columns):
        raise ValueError(f'{name}: invalid columns, missing {sorted(required - set(raw.columns))}')
    _reject(raw.filter(F.col('technology_id').isNull() | (F.trim('technology_id') == '')
                       | F.col('month').isNull() | ~F.col('month').rlike(r'^\d{4}-\d{2}-01$')
                       | F.to_date('month').isNull()), f'{name}: invalid keys')
    frame = raw.withColumn('month', F.to_date('month'))
    _reject(frame.groupBy(*KEYS).count().filter('count > 1'), f'{name}: duplicate keys')
    _reject(frame.select(*KEYS).join(calendar, KEYS, 'left_anti'), f'{name}: unexpected keys')
    _reject(calendar.join(frame.select(*KEYS), KEYS, 'left_anti'), f'{name}: missing keys')
    nullable = set(spec.get('nullable', []))
    for metric in spec['metrics']:
        col = F.col(metric)
        invalid = col.isNotNull() & (~col.rlike(r'^\d+$') | col.cast('long').isNull())
        if metric not in nullable:
            invalid = invalid | col.isNull()
        _reject(frame.filter(invalid).select(*KEYS, metric), f'{name}: invalid {metric}')
    frame = frame.select(*[F.col(c).cast('long').alias(c) if c in spec['metrics'] else F.col(c)
                           for c in frame.columns])
    if name == 'research':
        frame = frame.withColumn('coverage_status', F.lit('complete'))
    _reject(frame.filter(F.col('coverage_status').isNull()
                        | ~F.col('coverage_status').isin('complete', 'incomplete_source')),
            f'{name}: unsupported coverage status')
    complete = F.col('coverage_status') == 'complete'
    for metric in spec['primary']:
        _reject(frame.filter((complete & F.col(metric).isNull())
                             | (~complete & F.col(metric).isNotNull())).select(*KEYS, metric, 'coverage_status'),
                f'{name}: primary metric contradicts coverage')
        observed = 'observed_' + metric
        if observed in frame.columns:
            _reject(frame.filter(complete & (F.col(metric) != F.col(observed))).select(*KEYS, metric, observed),
                    f'{name}: observed metric disagrees with complete primary')
    return frame.withColumnRenamed('coverage_status', name + '_coverage_status')


def join_monthly(calendar, sources):
    result = calendar
    for name, frame in sources.items():
        overlapping = (set(result.columns) & set(frame.columns)) - set(KEYS)
        if overlapping:
            raise ValueError(f'{name}: overlapping columns {sorted(overlapping)}')
        result = result.join(frame, KEYS, 'left')
    complete = reduce(lambda a, b: a & b,
                      (F.col(name + '_coverage_status') == 'complete' for name in sources))
    return result.withColumn('all_sources_complete', complete).orderBy(*KEYS)


def run(spark, config, run_name):
    if Path(run_name).name != run_name or run_name in ('', '.', '..'):
        raise ValueError('Run name must be a single directory name')
    if (config['paths']['outputs']/run_name).exists():
        raise ValueError('Integration run already exists; use a new run name')
    lock = verify_freeze(config['dictionary_lock'])
    if lock['version'] != config['dictionary_version']:
        raise ValueError('Dictionary/project version mismatch')
    technologies = read_csv(config['technology_map'])
    window = config['window']
    calendar = build_calendar(spark, [t['technology_id'] for t in technologies],
                              window['start_month'], window['end_month'])
    before = {name: sha256(spec['path']) for name, spec in config['sources'].items()}
    sources = {name: prepare_source(spark, name, spec, calendar)
               for name, spec in config['sources'].items()}
    joined = join_monthly(calendar, sources).cache()
    try:
        rows = joined.collect()
        expected = len(technologies) * window['complete_months']
        if len(rows) != expected:
            raise ValueError(f'Unexpected joined row count: {len(rows)} != {expected}')
        if before != {name: sha256(spec['path']) for name, spec in config['sources'].items()}:
            raise ValueError('Source CSV changed during integration')
        output = config['paths']['outputs'] / run_name
        write_csv(output / 'technology_monthly_features.csv', [r.asDict() for r in rows], joined.columns)
        write_json(output / 'run.json', {
            'step': 14, 'generated_at': datetime.now(timezone.utc).isoformat(),
            'dictionary_version': lock['version'], 'window': window,
            'technology_count': len(technologies), 'rows': len(rows),
            'all_sources_complete_rows': sum(r.all_sources_complete for r in rows),
            'null_counts': {c: sum(r[c] is None for r in rows) for c in joined.columns},
            'schema': joined.schema.jsonValue(), 'spark_version': spark.version,
            'config_sha256': sha256(config['config_path']),
            'technology_map_sha256': sha256(config['technology_map']),
            'sources': {name: {'path': str(spec['path']), 'sha256': before[name]}
                        for name, spec in config['sources'].items()},
            'output_sha256': sha256(output / 'technology_monthly_features.csv'),
            'missing_data_policy': 'Strict full calendar; incomplete primary counts remain null; observed lower bounds retained.',
            'next_step': '15: persist validated features as Parquet; no scoring performed.',
        })
        return output
    finally:
        joined.unpersist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='config/integration.yml')
    parser.add_argument('--run', required=True)
    args = parser.parse_args()
    config = load_integration_config(args.config)
    spark = session(config)
    try:
        print(run(spark, config, args.run))
    finally:
        spark.stop()


if __name__ == '__main__':
    main()
