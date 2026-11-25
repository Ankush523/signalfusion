"""Cross-source join contracts: cardinality, missingness, and invalid handoffs."""
import pytest
from pyspark.sql import functions as F

from signalfusion.io import write_csv
from signalfusion.spark import session
from signalfusion.transform.build_gold import build_calendar, join_monthly, prepare_source


@pytest.fixture(scope='module')
def spark():
    instance = session({'spark': {'master': 'local[2]', 'shuffle_partitions': 2}})
    instance.sparkContext.setLogLevel('ERROR')
    yield instance
    instance.stop()


def test_join_preserves_zero_unknown_and_lower_bounds(spark, tmp_path):
    calendar = build_calendar(spark, ['X'], '2025-06-01', '2025-07-01')
    specs = {}
    fixture = {
        'research': ('publication_count', [(2, None, None), (0, None, None)]),
        'developer': ('push_events', [('', 'incomplete_source', 4), (0, 'complete', 0)]),
        'media': ('unique_articles', [('', 'incomplete_source', 1), (3, 'complete', 3)]),
    }
    for name, (metric, data) in fixture.items():
        rows = []
        for month, (value, status, observed) in zip(['2025-06-01', '2025-07-01'], data):
            row = {'technology_id': 'X', 'month': month, metric: value}
            if status:
                row.update(coverage_status=status, **{'observed_' + metric: observed})
            rows.append(row)
        path = tmp_path / (name + '.csv')
        write_csv(path, rows, rows[0].keys())
        specs[name] = {'path': path, 'metrics': [metric] + (['observed_' + metric] if name != 'research' else []),
                       'primary': [metric], 'nullable': [metric] if name != 'research' else []}
    frames = {name: prepare_source(spark, name, spec, calendar) for name, spec in specs.items()}
    june, july = join_monthly(calendar, frames).collect()
    assert june.publication_count == 2 and june.push_events is None and june.unique_articles is None
    assert june.observed_push_events == 4 and june.observed_unique_articles == 1
    assert not june.all_sources_complete
    assert july.publication_count == 0 and july.push_events == 0 and july.unique_articles == 3
    assert july.all_sources_complete
    assert dict(join_monthly(calendar, frames).dtypes)['month'] == 'date'
    assert dict(join_monthly(calendar, frames).dtypes)['push_events'] == 'bigint'


@pytest.mark.parametrize('fault,message', [
    ('duplicate', 'duplicate keys'), ('missing', 'missing keys'), ('extra', 'unexpected keys'),
    ('fraction', 'invalid push_events'), ('negative', 'invalid push_events'),
    ('overflow', 'invalid push_events'), ('date', 'invalid keys'),
    ('complete_null', 'contradicts coverage'), ('incomplete_zero', 'contradicts coverage'),
    ('unknown_status', 'unsupported coverage'), ('observed', 'observed metric disagrees'),
])
def test_invalid_sources_fail_before_join(spark, tmp_path, fault, message):
    row = {'technology_id': 'X', 'month': '2025-06-01', 'push_events': 2,
           'observed_push_events': 2, 'coverage_status': 'complete'}
    rows = [row]
    if fault == 'duplicate': rows = [row, row]
    elif fault == 'missing': rows = []
    elif fault == 'extra': rows = [row, dict(row, technology_id='UNKNOWN')]
    elif fault == 'fraction': row['push_events'] = '1.5'
    elif fault == 'negative': row['push_events'] = -1
    elif fault == 'overflow': row['push_events'] = '99999999999999999999'
    elif fault == 'date': row['month'] = '2025-06-02'
    elif fault == 'complete_null': row['push_events'] = ''
    elif fault == 'incomplete_zero': row.update(push_events=0, coverage_status='incomplete_source')
    elif fault == 'unknown_status': row['coverage_status'] = 'maybe'
    elif fault == 'observed': row['observed_push_events'] = 3
    path = tmp_path / 'source.csv'
    write_csv(path, rows, row.keys())
    spec = {'path': path, 'metrics': ['push_events', 'observed_push_events'],
            'primary': ['push_events'], 'nullable': ['push_events']}
    calendar = build_calendar(spark, ['X'], '2025-06-01', '2025-06-01')
    with pytest.raises(ValueError, match=message):
        prepare_source(spark, 'developer', spec, calendar)
