import copy
import pytest

from iatonoesis.run_contracts import canonical_sha256
from iatonoesis.selective_choice import freeze_choice, evaluate_choice

LABELS = ['supported', 'unknown', 'hazard']
TUPLE = 'a' * 64


def row(i, split, target, probabilities, *, group=None, site='S', status='scored'):
    return dict(id=i, split=split, group=group or i, site=site, target=target,
                probabilities=probabilities, status=status)


def cal():
    return [row(f'c{i}', 'calibration', label, dict(zip(LABELS, (.6, .2, .2) if i == 0 else
                (.2, .6, .2) if i == 1 else (.2, .2, .6))), site='C')
            for i, label in enumerate(LABELS)]


def freeze(rows=None, **overrides):
    config = dict(labels=LABELS, severe_pairs=[['hazard', 'supported']], tuple_sha256=TUPLE,
                  temperatures=[.5, 1., 2.], thresholds=[.5, .75, 1.], bins=4, seed=17,
                  draws=100, site_disjoint=True, data_class='synthetic')
    config.update(overrides)
    return freeze_choice(cal() if rows is None else rows, **config)


def report(rows, policy=None, **overrides):
    policy = freeze() if policy is None else policy
    config = dict(expected_sha256=canonical_sha256(policy), tuple_sha256=TUPLE, data_class='synthetic')
    config.update(overrides)
    return evaluate_choice(rows, policy, **config)


def test_calibration_only_grid_and_class_order():
    policy = freeze()
    assert policy['temperature'] == .5
    assert policy['labels'] == LABELS
    assert policy == freeze(list(reversed(cal())))
    assert policy['calibration_counts']['scored'] == 3
    assert policy['losses'][0] < policy['losses'][1] < policy['losses'][2]


def test_multiclass_curves_and_severe_pair_only():
    p = freeze(temperatures=[1.])
    rows = [row('t1','test','hazard',dict(zip(LABELS,(.8,.1,.1))),group='g'),
            row('t2','test','hazard',dict(zip(LABELS,(.1,.8,.1))),group='g'),
            row('t3','test','supported',dict(zip(LABELS,(.8,.1,.1)))),
            row('t4','test','hazard',None,status='held',site='B'),
            row('t5','test','unknown',dict(zip(LABELS,(.5,.5,0))),site='B')]
    r = report(rows,p)
    q = r['risk_coverage'][1]
    assert (q['attempted'],q['accepted'],q['errors'],q['severe_total'],q['severe_false_accepts']) == (5,3,2,3,1)
    assert q['risk'] == pytest.approx(2/3) and q['coverage'] == .6
    assert q['severe_false_accept_rate'] == pytest.approx(1/3)
    assert r['by_group']['g'][1]['errors'] == 2
    assert r['by_site']['B'][1]['accepted'] == 0
    assert r['status_counts']['held'] == 1
    assert r['raw_reliability'] == r['calibrated_reliability']
    assert r['raw_reliability']['n'] == 4
    assert r['raw_reliability']['brier'] == pytest.approx((1.46+1.46+.06+.5)/4)
    assert r['raw_reliability']['classwise']['hazard']['n'] == 4
    assert r['raw_risk_coverage'][1]['risk'] == q['risk']
    assert r['clinical_eligible'] is False
    assert report(list(reversed(rows)),p) == r


def test_all_abstain_and_degenerate_intervals():
    r = report([row('t1','test','hazard',None,status='unavailable'),
                row('t2','test','unknown',None,status='failed')])
    assert r['raw_reliability'] is None and r['calibrated_reliability'] is None
    assert r['risk_coverage'][0]['risk'] is None
    assert r['risk_coverage'][0]['intervals']['risk']['valid_draws'] == 0


def test_zero_one_endpoints_and_tie():
    r = report([row('t1','test','hazard',dict(zip(LABELS,(0,0,1)))),
                row('t2','test','unknown',dict(zip(LABELS,(.5,.5,0))))])
    assert r['risk_coverage'][-1]['accepted'] == 1
    assert r['risk_coverage'][0]['accepted'] == 1
    assert r['risk_coverage'][0]['intervals']['coverage']['valid_draws'] == 100


@pytest.mark.parametrize('bad', [{'supported':1}, dict(zip(LABELS,(.8,.8,0))),
                                  dict(zip(LABELS,(True,0,0))), dict(zip(LABELS,(float('nan'),0,0))),
                                  dict(zip(LABELS,(-.1,.1,1))), None])
def test_invalid_distribution(bad):
    with pytest.raises(ValueError,match='probabilit'):
        report([row('t','test','hazard',bad)])


@pytest.mark.parametrize('change,match', [({'group':'c0'},'overlap'),({'id':'c0'},'overlap'),
    ({'site':'C'},'overlap'),({'split':'calibration'},'partition'),({'target':'other'},'target'),
    ({'status':'held'},'non-scored'),({'status':'bogus'},'status')])
def test_invalid_or_leaking_row(change,match):
    x=row('t','test','hazard',dict(zip(LABELS,(.2,.2,.6))))
    x.update(change)
    with pytest.raises(ValueError,match=match): report([x])


def test_digest_tuple_scope_and_class_support():
    p=freeze(); r=[row('t','test','hazard',dict(zip(LABELS,(.2,.2,.6))))]
    bad=copy.deepcopy(p); bad['temperature']=2.
    with pytest.raises(ValueError,match='digest'): report(r,bad,expected_sha256=canonical_sha256(p))
    with pytest.raises(ValueError,match='tuple'): report(r,p,tuple_sha256='b'*64)
    with pytest.raises(ValueError,match='synthetic'): report(r,p,data_class='public')
    with pytest.raises(ValueError,match='all classes'): freeze(cal()[:-1])
    with pytest.raises(ValueError,match='synthetic'): freeze(data_class='public')


@pytest.mark.parametrize('overrides', [{'labels':['x','x']},{'severe_pairs':[['hazard','hazard']]},
    {'severe_pairs':[['missing','supported']]},{'severe_pairs':[['hazard','supported'],['hazard','supported']]},
    {'thresholds':[.9,.5]},{'labels':['../bad','unknown','hazard']}])
def test_invalid_policy_config(overrides):
    with pytest.raises(ValueError): freeze(**overrides)


def test_exact_threshold_and_raw_curve_at_unit_temperature():
    p=freeze(temperatures=[1.])
    r=report([row('t','test','hazard',dict(zip(LABELS,(.1,.15,.75))))],p)
    assert r['risk_coverage'][1]['accepted'] == 1
    assert r['raw_risk_coverage'] == r['risk_coverage']


def test_policy_negatives_and_bounds():
    p=freeze(); r=[row('t','test','hazard',dict(zip(LABELS,(.2,.2,.6))))]
    for change in ({'schema_version':'0.2.0'},{'temperature':4.}):
        with pytest.raises(ValueError): report(r,dict(p,**change))
    with pytest.raises(ValueError,match='bounded'): freeze([])
    with pytest.raises(ValueError,match='two groups'): freeze([dict(x,group='same') for x in cal()])
    with pytest.raises(ValueError,match='fields'): report([dict(r[0],raw_text='forbidden')])
    with pytest.raises(ValueError,match='identity'): report(r+r)
    with pytest.raises(ValueError,match='identity'): report([dict(r[0],id='../x')])
    assert report([dict(r[0],site='C')],freeze(site_disjoint=False))['by_site']['C']
