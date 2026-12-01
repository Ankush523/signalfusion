"""Frozen global log1p/P5/P95 normalization; unknown metrics remain unknown."""
from pyspark.sql import functions as F

METRICS = {'R': 'publication_count', 'D': 'push_events', 'M': 'unique_articles'}


def fit_bounds(features, start_month, end_month, lower=0.05, upper=0.95):
    if not 0 <= lower < upper <= 1:
        raise ValueError('Percentiles must satisfy 0 <= lower < upper <= 1')
    reference = features.filter(F.col('month').between(start_month, end_month))
    results = reference.agg(*[
        expression
        for component, metric in METRICS.items()
        for expression in (
            F.percentile(F.log1p(metric), [lower, upper]).alias(component),
            F.count(metric).alias(component+'_n'),
            F.sum(F.when(F.col(metric) < 0, 1).otherwise(0)).alias(component+'_negative'),
        )]).first()
    bounds = {}
    for component, metric in METRICS.items():
        values = results[component]
        if results[component+'_negative']:
            raise ValueError(f'Negative primary metric: {metric}')
        if not values or values[0] is None or values[1] is None or values[1] <= values[0]:
            raise ValueError(f'Undefined or degenerate percentile bounds: {metric}')
        bounds[component] = {'metric': metric, 'p5_log': values[0], 'p95_log': values[1],
                             'reference_non_null_rows': results[component+'_n']}
    return bounds


def apply_bounds(features, bounds):
    result = features
    for component, metric in METRICS.items():
        bound = bounds[component]
        if bound['metric'] != metric or bound['p95_log'] <= bound['p5_log']:
            raise ValueError(f'Invalid frozen bounds: {component}')
        logged = F.log1p(metric)
        unbounded = 100.0 * (logged-bound['p5_log'])/(bound['p95_log']-bound['p5_log'])
        # Spark least/greatest skip NULLs, so guard the clipping explicitly.
        result = result.withColumn(metric+'_log', logged).withColumn(
            component, F.when(F.col(metric).isNotNull(), F.greatest(F.lit(0.0), F.least(F.lit(100.0), unbounded))))
    return result
