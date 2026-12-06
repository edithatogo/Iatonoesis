import copy

import pytest

from iatonoesis.run_contracts import canonical_sha256
from iatonoesis.selective_assurance import freeze_calibration, evaluate_frozen

TUPLE = 'a' * 64


def row(i, partition, target, probability, *, group=None, site='A', status='scored'):
    return dict(id=i, split=partition, group=group or i, site=site,
                target=target, probability=probability, status=status)


def calibration_rows():
    return [row(f'c{i}', 'calibration', y, p, site='cal') for i, (y, p) in
            enumerate([(0, .25), (0, .25), (0, .25), (1, .25),
                       (0, .75), (1, .75), (1, .75), (1, .75)])]


def freeze(rows=None, **kwargs):
    config = dict(tuple_sha256=TUPLE, temperatures=[.5, 1., 2.], thresholds=[.5, .75, .9],
                  bins=4, seed=17, draws=100, site_disjoint=True, data_class='synthetic')
    config.update(kwargs)
    return freeze_calibration(calibration_rows() if rows is None else rows, **config)


def evaluate(rows, policy=None, **kwargs):
    policy = freeze() if policy is None else policy
    config = dict(expected_sha256=canonical_sha256(policy), tuple_sha256=TUPLE,
                  data_class='synthetic')
    config.update(kwargs)
    return evaluate_frozen(rows, policy, **config)


def test_calibration_only_frozen_temperature_and_reliability():
    policy = freeze()
    assert policy['temperature'] == 1.
    assert policy['calibration_counts']['scored'] == 8
    assert policy == freeze(list(reversed(calibration_rows())))
    result = evaluate([row('t1', 'test', 1, .75), row('t2', 'test', 0, .25)], policy)
    assert result['raw_reliability']['positive']['brier'] == pytest.approx(.0625)
    assert result['calibrated_reliability'] == result['raw_reliability']
    assert result['policy_sha256'] == canonical_sha256(policy)
    assert result['clinical_eligible'] is False


def test_complete_denominators_severe_errors_and_ties():
    rows = [row('t1', 'test', 1, .25, group='g1'), row('t2', 'test', 0, .1, group='g1'),
            row('t3', 'test', 1, None, status='unavailable', site='B'),
            row('t4', 'test', 0, .5, site='B'), row('t5', 'test', 1, None, status='held', site='B')]
    result = evaluate(rows)
    point = result['risk_coverage'][1]
    assert point['attempted'] == 5 and point['accepted'] == 2 and point['errors'] == 1
    assert point['coverage'] == .4 and point['risk'] == .5
    assert point['severe_total'] == 3 and point['severe_false_accepts'] == 1
    assert point['severe_false_accept_rate'] == pytest.approx(1/3)
    assert result['status_counts']['unavailable'] == 1
    assert result['status_counts']['held'] == 1
    assert result['by_site']['B'][1]['accepted'] == 0
    assert result['by_group']['g1'][1]['risk'] == .5
    assert result['risk_coverage'][2]['accepted'] == 1
    assert result == evaluate(list(reversed(rows)))


def test_all_abstain_has_no_invented_risk_or_calibration():
    result = evaluate([row('t1', 'test', 1, None, status='abstained'),
                       row('t2', 'test', 0, None, status='failed')])
    assert result['raw_reliability'] is None and result['calibrated_reliability'] is None
    for point in result['risk_coverage']:
        assert point['coverage'] == 0 and point['risk'] is None
        assert point['intervals']['risk']['valid_draws'] == 0
        assert point['intervals']['risk']['lower'] is None


def test_group_bootstrap_and_undefined_intervals():
    rows = [row('t1', 'test', 1, .9), row('t2', 'test', 0, .1)]
    point = evaluate(rows)['risk_coverage'][0]
    assert point['intervals']['risk']['lower'] == point['intervals']['risk']['upper'] == 0
    assert point['intervals']['coverage']['lower'] == point['intervals']['coverage']['upper'] == 1
    assert point['intervals']['risk']['valid_draws'] == 100
    single = evaluate([rows[0]])['risk_coverage'][0]
    assert single['intervals']['coverage']['lower'] is None
    assert single['intervals']['coverage']['valid_draws'] == 0


@pytest.mark.parametrize('bad', [float('nan'), float('inf'), -1, 1.1, True, None])
def test_invalid_probability_rejected(bad):
    with pytest.raises(ValueError, match='probability'):
        evaluate([row('t', 'test', 0, bad)])


@pytest.mark.parametrize('change,match', [({'split':'calibration'}, 'partition'),
                                          ({'group':'c0'}, 'group overlap'),
                                          ({'id':'c0'}, 'ID overlap'),
                                          ({'site':'cal'}, 'site overlap'),
                                          ({'target':True}, 'target'),
                                          ({'status':'held'}, 'non-scored'),
                                          ({'status':'unknown'}, 'status')])
def test_test_admission_fails_closed(change, match):
    item = row('t', 'test', 0, .2)
    item.update(change)
    with pytest.raises(ValueError, match=match):
        evaluate([item])


def test_calibration_degenerate_and_test_excluded():
    with pytest.raises(ValueError, match='both classes'):
        freeze([row('c', 'calibration', 1, .8)])
    with pytest.raises(ValueError, match='partition'):
        freeze([row('t', 'test', 1, .8)])
    with pytest.raises(ValueError, match='duplicate'):
        freeze(calibration_rows() + [calibration_rows()[0]])


def test_policy_digest_tuple_and_synthetic_scope():
    policy = freeze()
    test = [row('t', 'test', 0, .2)]
    changed = copy.deepcopy(policy)
    changed['temperature'] = 2.
    with pytest.raises(ValueError, match='digest'):
        evaluate(test, changed, expected_sha256=canonical_sha256(policy))
    with pytest.raises(ValueError, match='tuple'):
        evaluate(test, policy, tuple_sha256='b'*64)
    with pytest.raises(ValueError, match='synthetic'):
        evaluate(test, policy, data_class='public')
    with pytest.raises(ValueError, match='synthetic'):
        freeze(data_class='public')


@pytest.mark.parametrize('config', [{'thresholds':[.9,.5]}, {'thresholds':[.4]},
                                     {'temperatures':[0,1]}, {'bins':0}, {'draws':0},
                                     {'seed':True}, {'site_disjoint':1}, {'tuple_sha256':'bad'}])
def test_config_invalid(config):
    with pytest.raises(ValueError):
        freeze(**config)


def test_closed_fields_and_bounds():
    with pytest.raises(ValueError, match='bounded'):
        freeze([])
    item = row('t', 'test', 0, .2)
    with pytest.raises(ValueError, match='fields'):
        evaluate([dict(item, secret='synthetic forbidden field')])
    with pytest.raises(ValueError, match='identifier'):
        evaluate([dict(item, site='../site')])
    with pytest.raises(ValueError, match='two groups'):
        freeze([dict(r, group='same') for r in calibration_rows()])


def test_policy_version_and_temperature_and_site_option():
    policy = freeze()
    test = [row('t', 'test', 0, .2, site='cal')]
    with pytest.raises(ValueError, match='scope or version'):
        evaluate(test, dict(policy, schema_version='0.2.0'))
    with pytest.raises(ValueError, match='frozen temperature'):
        evaluate(test, dict(policy, temperature=4.))
    result = evaluate(test, freeze(site_disjoint=False))
    assert result['by_site']['cal'][0]['accepted'] == 1
