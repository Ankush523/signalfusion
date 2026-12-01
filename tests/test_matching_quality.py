import pytest
from signalfusion.evaluation.matching_quality import summarize,validate_reviews


def row(identifier,kind='matched_for_precision',decision='correct'):
    return dict(technology_id='X',record_id=identifier,review_kind=kind,decision=decision,
                reviewer='assistant',reviewed_at='2026-12-01',notes='Documented scope-based rationale')


def test_precision_uncertainty_and_spot_checks_are_separate():
    rows=[row('1'),row('2',decision='incorrect'),row('3',decision='unclear'),
          row('4','unmatched_spot_check','incorrect')]
    result=summarize(rows)
    assert result['sample_precision_excluding_unclear']==.5
    assert result['confirmed_correct_fraction_all_sampled']==pytest.approx(1/3)
    assert result['unclear']==1 and result['unmatched_confirmed_missed_relevant']==1
    assert result['sampled_matches']==3


def test_empty_or_all_unclear_does_not_become_perfect_precision():
    assert summarize([])['sample_precision_excluding_unclear'] is None
    assert summarize([row('1',decision='unclear')])['sample_precision_excluding_unclear'] is None


def test_reviews_cannot_drop_duplicate_or_leave_unexplained_records():
    original=[row('1'),row('2')]
    assert validate_reviews(original,original)
    for reviewed in [[row('1')],[row('1'),row('1')],[row('1'),dict(row('2'),notes='')]]:
        with pytest.raises(ValueError):validate_reviews(original,reviewed)
