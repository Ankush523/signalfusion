"""As-of-month eligibility and ranking by 3-Month TMI Change."""
from pyspark.sql import functions as F, Window


def rank_emerging(scores, as_of_month, minimum_tmi=30):
    latest = scores.filter(F.col('month') == F.lit(as_of_month).cast('date'))
    audit = latest.withColumn('ranking_status',
        F.when(F.col('TMI').isNull(), 'unknown_current_TMI')
         .when(F.col('TMI_Change_3M').isNull(), 'unknown_three_month_change')
         .when(F.col('TMI') < minimum_tmi, 'below_minimum_TMI').otherwise('eligible'))
    ranked = audit.filter("ranking_status = 'eligible'").withColumn('rank', F.row_number().over(
        Window.orderBy(F.desc('TMI_Change_3M'), F.asc('technology_id'))))
    columns = ['rank', 'technology_id', 'canonical_name', 'month', 'TMI', 'TMI_Change_3M', 'R', 'D', 'M', 'Hype_Gap']
    return ranked.select(*columns).orderBy('rank'), audit.orderBy('technology_id')
