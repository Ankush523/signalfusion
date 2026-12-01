"""Frozen equal-weight TMI and exact calendar-month three-month change."""
from pyspark.sql import functions as F


def add_tmi(scores):
    return scores.withColumn('TMI', (F.col('R')+F.col('D')+F.col('M'))/3.0)


def add_three_month_change(scores):
    previous = scores.select('technology_id', F.add_months('month', 3).alias('month'),
                             F.col('TMI').alias('TMI_3M_ago'))
    return scores.join(previous, ['technology_id', 'month'], 'left').withColumn(
        'TMI_Change_3M', F.col('TMI')-F.col('TMI_3M_ago'))
