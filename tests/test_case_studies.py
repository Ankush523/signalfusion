import math
import pytest
from signalfusion.evaluation.case_studies import exclude_reviewed,score_rows,lag_summary


def test_exclusions_are_technology_specific_and_must_be_counted():
    articles=[dict(technology_id=t,url_norm='same/article',counted='true') for t in ['A','B']]
    exclusions=[dict(technology_id='A',url_norm='same/article')]
    result=exclude_reviewed(articles,exclusions)
    assert [r['counted'] for r in result]==['false','true']
    assert articles[0]['counted']=='true'  # baseline is not mutated
    with pytest.raises(ValueError):exclude_reviewed(articles,exclusions*2)
    with pytest.raises(ValueError):exclude_reviewed(articles,[dict(technology_id='C',url_norm='unknown')])


def test_sensitivity_scores_preserve_unknowns_and_calendar_offsets():
    rows=[dict(technology_id='A',month=m,publication_count=3,push_events=d,unique_articles=0)
          for m,d in [('2025-01-01',1),('2025-02-01',''),('2025-04-01',3),('2025-05-01',3)]]
    bounds={c:dict(p5_log=0,p95_log=math.log(4)) for c in ['R','D','M']}
    scores=score_rows(rows,bounds)
    assert scores['A','2025-02-01']['TMI'] is None
    assert scores['A','2025-01-01']['TMI']==pytest.approx(50)
    assert scores['A','2025-04-01']['TMI_Change_3M']==pytest.approx(100/6)
    assert scores['A','2025-05-01']['TMI_Change_3M'] is None


def test_sparse_or_constant_sensitivity_series_have_no_peak():
    rows={('A',f'2025-{i:02}-01'):dict(R=float(i),D=float(i*i),M=0.) for i in range(1,13)}
    summary=lag_summary(rows,'A','R','M')
    assert summary['best_lag_months'] is None and summary['best_correlation'] is None
