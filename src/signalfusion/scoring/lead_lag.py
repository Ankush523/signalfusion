"""Calendar-aligned pairwise Pearson correlations; exploratory, not causal."""
from pyspark.sql import functions as F, Window

PAIRS = [('research_to_developer', 'R', 'D'), ('research_to_media', 'R', 'M'),
         ('developer_to_media', 'D', 'M')]


def analyze(scores, maximum_lag=12, minimum_pairs=8):
    if maximum_lag < 0 or minimum_pairs < 3:
        raise ValueError('Invalid lead-lag analysis parameters')
    spark = scores.sparkSession
    definitions = spark.createDataFrame(PAIRS, 'pair string, leading_component string, following_component string')
    lags = spark.range(maximum_lag+1).select(F.col('id').cast('int').alias('lag_months'))
    base = scores.select('technology_id', 'month', 'R', 'D', 'M').crossJoin(definitions).crossJoin(lags)
    base = base.withColumn('target_month', F.expr('add_months(month, lag_months)'))
    future = scores.select('technology_id', F.col('month').alias('target_month'),
                           *[F.col(c).alias('future_'+c) for c in ['R', 'D', 'M']])
    aligned = base.join(future, ['technology_id', 'target_month'], 'left')
    aligned = aligned.withColumn('x', F.create_map(*[v for c in ['R', 'D', 'M'] for v in [F.lit(c), F.col(c)]])[F.col('leading_component')])
    aligned = aligned.withColumn('y', F.create_map(*[v for c in ['R', 'D', 'M'] for v in [F.lit(c), F.col('future_'+c)]])[F.col('following_component')])
    valid = F.col('x').isNotNull() & F.col('y').isNotNull()
    aligned = aligned.withColumn('x', F.when(valid, F.col('x'))).withColumn('y', F.when(valid, F.col('y')))
    correlations = aligned.groupBy('technology_id', 'pair', 'lag_months').agg(
        F.count('x').alias('n_pairs'), F.var_pop('x').alias('x_variance'),
        F.var_pop('y').alias('y_variance'), F.corr('x', 'y').alias('_correlation'))
    correlations = correlations.withColumn('status',
        F.when(F.col('n_pairs') < minimum_pairs, 'insufficient_pairs')
         .when((F.col('x_variance') <= 0) | (F.col('y_variance') <= 0), 'constant_series')
         .when(F.col('_correlation').isNull() | F.isnan('_correlation'), 'undefined_correlation').otherwise('ok'))
    correlations = correlations.withColumn('correlation', F.when(F.col('status') == 'ok', F.col('_correlation'))).drop('_correlation')
    best = correlations.filter("status = 'ok'").withColumn('_rank', F.row_number().over(
        Window.partitionBy('technology_id', 'pair').orderBy(F.desc('correlation'), F.asc('lag_months')))).filter('_rank = 1')
    best = best.select('technology_id', 'pair', F.col('lag_months').alias('best_lag_months'),
                       F.col('correlation').alias('best_correlation'), F.col('n_pairs').alias('best_n_pairs'))
    zero = correlations.filter('lag_months = 0').select('technology_id', 'pair', F.col('correlation').alias('zero_lag_correlation'))
    universe = scores.select('technology_id').distinct().crossJoin(definitions.select('pair'))
    summary = universe.join(best, ['technology_id', 'pair'], 'left').join(zero, ['technology_id', 'pair'], 'left')
    summary = summary.withColumn('status',
        F.when(F.col('best_lag_months').isNull(), 'no_valid_lag')
         .when(F.col('best_correlation') <= 0, 'no_positive_association')
         .when(F.col('best_lag_months') == 0, 'contemporaneous_peak').otherwise('positive_descriptive_peak'))
    return correlations.orderBy('technology_id', 'pair', 'lag_months'), summary.orderBy('technology_id', 'pair')
