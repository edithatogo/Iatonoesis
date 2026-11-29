"""Synthetic acceptance cases for harmonised state analysis, without source calls."""
import copy
import math

import pytest

from iatonoesis import state_harmonised as m


def source_row(identifier, split='development', history=None, targets=None):
    return dict(id=identifier, split=split,
                history=[70.] * 6 if history is None else history,
                targets={'1': 71., '3': 73., '6': 76.} if targets is None else targets)


def test_project_fixes_window_and_preserves_inputs():
    rows = [source_row('a'), source_row('b', 'test', targets={'3': 90.}),
            source_row('c', 'calibration', history=[None] * 6, targets={})]
    before = copy.deepcopy(rows)
    assert m.project(rows, 1) == [dict(id='a', split='development', history=[70.] * 6, target=71.)]
    assert [r['id'] for r in m.project(rows, 3)] == ['a', 'b']
    assert rows == before


@pytest.mark.parametrize('mutate', [
    lambda rows: rows.append(copy.deepcopy(rows[0])),
    lambda rows: rows[0].update(id=''),
    lambda rows: rows[0].update(split='quarantine'),
    lambda rows: rows[0].update(history=[70.] * 5),
    lambda rows: rows[0]['history'].__setitem__(0, float('nan')),
    lambda rows: rows[0]['history'].__setitem__(0, True),
    lambda rows: rows[0]['targets'].update({'1': float('inf')}),
    lambda rows: rows[0]['targets'].update({'1': False}),
])
def test_project_rejects_malformed_cases(mutate):
    rows = [source_row('a')]
    mutate(rows)
    with pytest.raises(ValueError):
        m.project(rows, 1)


@pytest.mark.parametrize('horizon', [0, 2, '1', True])
def test_project_rejects_unknown_window(horizon):
    with pytest.raises(ValueError):
        m.project([source_row('a')], horizon)


def test_project_validates_ineligible_ids_and_history():
    rows = [source_row('a', targets={}), source_row('a', targets={})]
    with pytest.raises(ValueError):
        m.project(rows, 1)
    with pytest.raises(ValueError):
        m.project([source_row('a', history=[float('nan')] * 6, targets={})], 1)


def test_subsampling_is_nested_reorder_invariant_and_target_blind():
    rows = m.project([source_row(f'dev-{i}') for i in range(40)] +
                     [source_row('heldout', 'test')], 1)
    small = m.select_rows(rows, 'development', 10, 7139)
    large = m.select_rows(list(reversed(rows)), 'development', 25, 7139)
    assert [r['id'] for r in small] == [r['id'] for r in large[:10]]
    changed = copy.deepcopy(rows)
    for i, row in enumerate(changed):
        row['target'] = -100000. + i
    assert [r['id'] for r in m.select_rows(changed, 'development', 25, 7139)] == [r['id'] for r in large]
    assert 'heldout' not in {r['id'] for r in large}


@pytest.mark.parametrize('count', [0, -1, 41, 1.5, True])
def test_subsampling_rejects_impossible_or_invalid_size(count):
    rows = m.project([source_row(f'dev-{i}') for i in range(40)], 1)
    with pytest.raises(ValueError):
        m.select_rows(rows, 'development', count, 7139)


def frozen_source(prefix, development, calibration, test=12):
    rows = [source_row(f'{prefix}-{split}-{i}', split)
            for split, count in [('development', development),
                                 ('calibration', calibration), ('test', test)]
            for i in range(count)]
    return dict(rows=rows, provenance={})


def test_plan_uses_smallest_eligible_window_and_split_without_outcomes():
    sources = {'2019': frozen_source('a', 40, 24),
               '2012': frozen_source('b', 60, 30)}
    for row in sources['2019']['rows'][:12]:
        del row['targets']['6']
    for row in sources['2019']['rows'][40:44]:
        del row['targets']['3']
    result = m.plan(sources)
    assert result['common_development'] == 28
    assert result['common_calibration'] == 20
    assert result['learning_sizes'] == [10, 14, 28]
    assert tuple(result['seeds']) == (7139, 7140, 7141)
    changed = copy.deepcopy(sources)
    for source in changed.values():
        for row in source['rows']:
            row['targets'] = {h: -10000. for h in row['targets']}
    assert m.plan(changed) == result


def test_plan_minimum_size_and_duplicate_learning_sizes():
    sources = {'2019': frozen_source('a', 10, 10),
               '2012': frozen_source('b', 30, 30)}
    assert m.plan(sources)['learning_sizes'] == [10]
    sources['2019'] = frozen_source('a', 10, 9)
    with pytest.raises(ValueError):
        m.plan(sources)
    sources['2019'] = frozen_source('a', 9, 10)
    with pytest.raises(ValueError):
        m.plan(sources)


HISTORIES = ([70.] * 6, [70.] * 4 + [None, None],
             [70.] + [None] * 5)
JOINT_KEYS = ('recency_0:missing_0', 'recency_1_2:missing_1_2',
              'recency_3_plus:missing_3_plus')


@pytest.mark.parametrize('history,key', tuple(zip(HISTORIES, JOINT_KEYS)))
def test_joint_key_uses_last_observed_bin_and_missing_count(history, key):
    assert m.joint_key(history) == key


def joint_fixture(counts, differences):
    rows, last, ridge = [], [], []
    for cell, (history, n, delta) in enumerate(zip(HISTORIES, counts, differences)):
        for i in range(n):
            target = 70. + i
            rows.append(dict(id=f'{cell}-{i}', split='test', history=list(history), target=target))
            last.append(target + 5.)
            ridge.append(target + 5. + delta)
    return rows, {'last': last, 'ridge': ridge}, {'last': 6., 'ridge': 6.}


def test_joint_summary_conserves_denominators_losses_and_metrics():
    rows, predictions, radii = joint_fixture((12, 20, 30), (2., -1., 3.))
    result = m.joint_summary(rows, predictions, radii)
    overall, cells = result['overall'], result['cells']
    assert overall['n'] == len(rows) == 62
    assert len(cells) == 9
    assert sum(cell['n'] for cell in cells.values()) == 62
    expected_delta = (12 * 2 - 20 + 30 * 3) / 62
    assert overall['paired_difference']['ridge'] == pytest.approx(expected_delta)
    for key, n, delta in zip(JOINT_KEYS, (12, 20, 30), (2., -1., 3.)):
        cell = cells[key]
        assert cell['n'] == n and cell['status'] == 'available'
        assert cell['paired_difference']['ridge'] == delta
    for arm in predictions:
        weighted_mae = sum(cell['n'] * cell['arms'][arm]['mae']
                           for cell in cells.values() if cell['n']) / 62
        assert weighted_mae == pytest.approx(overall['arms'][arm]['mae'])
    assert all(cell['status'] == 'empty' for cell in cells.values() if not cell['n'])


def test_joint_summary_small_and_complementary_mask_is_outcome_independent():
    rows, predictions, radii = joint_fixture((2, 12, 30), (2., -1., 3.))
    result = m.joint_summary(rows, predictions, radii)
    cells = result['cells']
    assert cells[JOINT_KEYS[0]]['status'] == 'suppressed_small'
    assert cells[JOINT_KEYS[2]]['status'] == 'suppressed_complementary'
    assert cells[JOINT_KEYS[1]]['status'] == 'available'
    for key in (JOINT_KEYS[0], JOINT_KEYS[2]):
        assert cells[key]['arms'] is None
        assert cells[key]['paired_difference'] is None
    changed_predictions = {arm: [value * 10 for value in values]
                           for arm, values in predictions.items()}
    changed = m.joint_summary(rows, changed_predictions, radii)
    assert {k: (v['n'], v['status']) for k, v in changed['cells'].items()} == {
        k: (v['n'], v['status']) for k, v in cells.items()}


def test_common_standardisation_uses_equal_sources_on_supported_joint_cells():
    a = m.joint_summary(*joint_fixture((90, 10, 0), (1., 3., 0.)))
    b = m.joint_summary(*joint_fixture((50, 40, 10), (-1., 1., 2.)))
    result = m.common_standardisation(a, b)
    w = (.9 + 50 / 90) / 2
    assert set(result['included_cells']) == set(JOINT_KEYS[:2])
    assert result['support'] == {'2019': 100, '2012': 90}
    assert result['weights'][JOINT_KEYS[0]] == pytest.approx(w)
    assert sum(result['weights'].values()) == pytest.approx(1.)
    assert result['paired_difference']['2019']['ridge'] == pytest.approx(w + 3 * (1 - w))
    assert result['paired_difference']['2012']['ridge'] == pytest.approx(-w + 1 - w)


def test_common_standardisation_never_recovers_suppressed_cells():
    a = m.joint_summary(*joint_fixture((2, 12, 30), (2., -1., 3.)))
    b = m.joint_summary(*joint_fixture((20, 12, 30), (2., -1., 3.)))
    result = m.common_standardisation(a, b)
    assert result['included_cells'] == [JOINT_KEYS[1]]
    assert result['support'] == {'2019': 12, '2012': 12}
    c = m.joint_summary(*joint_fixture((20, 0, 30), (1., 0., 2.)))
    assert m.common_standardisation(a, c)['status'] == 'unavailable'


def test_cluster_bootstrap_carries_perfectly_anticorrelated_windows():
    # Every person's equal-window mean is exactly zero. Separate window
    # resampling would incorrectly give this contrast a nonzero interval.
    differences = {f'subject-{i}': {'1': float(i), '3': -float(i), '6': 0.}
                   for i in range(12)}
    result = m.cluster_bootstrap(differences, seed=13, draws=200)
    assert result['subject_n'] == 12
    assert result['windows']['1']['difference'] == 5.5
    assert result['windows']['3']['difference'] == -5.5
    assert result['windows']['1']['lower'] < result['windows']['1']['upper']
    assert result['equal_window_mean']['difference'] == 0.
    assert result['equal_window_mean']['lower'] == 0.
    assert result['equal_window_mean']['upper'] == 0.


def test_cluster_bootstrap_respects_missing_windows_and_equal_window_weighting():
    differences = {f'subject-{i}': {'1': 1.} for i in range(20)}
    for i in range(10):
        differences[f'subject-{i}'].update({'3': 3., '6': 8.})
    result = m.cluster_bootstrap(differences, seed=9, draws=100)
    assert result['subject_n'] == 20
    assert result['draws'] == 100 and result['seed'] == 9
    assert {h: v['n'] for h, v in result['windows'].items()} == {'1': 20, '3': 10, '6': 10}
    assert result['equal_window_mean']['difference'] == 4.
    assert result['equal_window_mean']['lower'] == result['equal_window_mean']['upper'] == 4.
    assert m.cluster_bootstrap(dict(reversed(list(differences.items()))), seed=9, draws=100) == result


@pytest.mark.parametrize('draws', [0, -1, 1.5, True])
def test_cluster_bootstrap_rejects_invalid_draw_count(draws):
    differences = {str(i): {'1': 1., '3': 2., '6': 3.} for i in range(10)}
    with pytest.raises(ValueError):
        m.cluster_bootstrap(differences, draws=draws)


def test_cluster_bootstrap_rejects_insufficient_or_invalid_windows():
    differences = {str(i): {'1': 1., '3': 2., '6': 3.} for i in range(10)}
    bad = copy.deepcopy(differences)
    del bad['0']['6']
    with pytest.raises(ValueError):
        m.cluster_bootstrap(bad)
    bad = copy.deepcopy(differences)
    bad['0']['3'] = math.nan
    with pytest.raises(ValueError):
        m.cluster_bootstrap(bad)

