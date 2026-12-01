"""Auditable review completeness and source/technology sample precision."""
from collections import Counter

KEYS = ('technology_id', 'record_id', 'review_kind')
DECISIONS = {'correct', 'incorrect', 'unclear'}


def validate_reviews(original, reviewed):
    original_keys = [tuple(r[k] for k in KEYS) for r in original]
    keys = [tuple(r[k] for k in KEYS) for r in reviewed]
    if len(keys) != len(set(keys)) or len(original_keys) != len(set(original_keys)):
        raise ValueError('Duplicate review record keys')
    if set(keys) != set(original_keys):
        raise ValueError('Reviewed records differ from the frozen sample')
    for row in reviewed:
        if row['decision'] not in DECISIONS or not all(row.get(c,'').strip() for c in ['reviewer','reviewed_at','notes']):
            raise ValueError('Every reviewed record needs a decision, reviewer, date and rationale')
    return True


def summarize(rows, technology_id='ALL'):
    if technology_id != 'ALL':rows = [r for r in rows if r['technology_id']==technology_id]
    matched = [r for r in rows if r['review_kind']=='matched_for_precision']
    c = Counter(r['decision'] for r in matched)
    decided = c['correct']+c['incorrect']
    unmatched = Counter(r['decision'] for r in rows if r['review_kind']=='unmatched_spot_check')
    return {'technology_id':technology_id,'sampled_matches':len(matched),
            'correct':c['correct'],'incorrect':c['incorrect'],'unclear':c['unclear'],
            'pending':sum(r['decision'] not in DECISIONS for r in matched),
            'sample_precision_excluding_unclear':c['correct']/decided if decided else None,
            'confirmed_correct_fraction_all_sampled':c['correct']/len(matched) if matched else None,
            'decided_fraction':decided/len(matched) if matched else None,
            'unmatched_spot_checks':sum(unmatched.values()),
            'unmatched_correctly_excluded':unmatched['correct'],
            'unmatched_confirmed_missed_relevant':unmatched['incorrect'],
            'unmatched_unclear':unmatched['unclear']}
