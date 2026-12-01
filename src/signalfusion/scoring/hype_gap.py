"""Media minus the mean research/developer score, in score points."""
from pyspark.sql import functions as F


def add_hype_gap(scores):
    return scores.withColumn('Hype_Gap', F.col('M')-(F.col('R')+F.col('D'))/2.0)
