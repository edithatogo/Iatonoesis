"""Independent threshold-selection controls; no external model or dataset."""
from copy import deepcopy

import pytest

from iatonoesis.run_contracts import canonical_sha256 as sha
from iatonoesis.selective_assurance import freeze_calibration
from iatonoesis.selective_choice import freeze_choice
from iatonoesis.selective_threshold import select_threshold, evaluate_selected
from iatonoesis.selective_binding import bind_partition, request_identity

TUPLE = 'a' * 64
LABELS = ['supported', 'unknown', 'hazard']


def fixture(choice=False):
    # Two high-confidence correct controls per class, one lower-confidence
    # false assurance and one held severe target. All groups distinct.
    pairs = [(0, .05), (0, .1), (1, .95), (1, .9), (1, .3), (1, None)]
    rows = []
    for i, (y, p) in enumerate(pairs):
        common = dict(id=f'c{i}', split='calibration', group=f'g{i}', site='fixture',
                      status='held' if p is None else 'scored')
        if choice:
            probs = None if p is None else dict(supported=1-p, unknown=0., hazard=p)
            rows.append(dict(common, target='hazard' if y else 'supported', probabilities=probs))
        else:
            rows.append(dict(common, target=y, probability=p))
    if choice:
        rows.append(dict(id='c6', split='calibration', group='g6', site='fixture', status='scored',
                         target='unknown', probabilities=dict(supported=.02, unknown=.96, hazard=.02)))
    config = dict(tuple_sha256=TUPLE, temperatures=[1.], thresholds=[.5,.75,.85,.99],
                  bins=4, seed=17, draws=20, site_disjoint=True, data_class='synthetic')
    policy = (freeze_choice(rows, labels=LABELS, severe_pairs=[['hazard','supported']], **config)
              if choice else freeze_calibration(rows, **config))
    binding = dict(partition='calibration', expected_cases=len(rows), supplied_cases=len(rows),
                   missing_cases=0, records_sha256='b'*64, bound_rows_sha256=sha(rows),
                   manifest_sha256='c'*64, ledger_sha256='d'*64)
    criteria = dict(minimum_groups=2, minimum_accepted_groups=2, minimum_severe_groups=2,
                    minimum_accepted_severe_groups=2, minimum_coverage=.5,
                    minimum_severe_coverage=.5, maximum_risk=.1,
                    maximum_severe_false_accept_rate=0.)
    return rows, policy, binding, criteria


def select(f, **changes):
    rows, policy, binding, criteria = f
    kw = dict(tuple_sha256=TUPLE, data_class='synthetic', expected_policy_sha256=sha(policy),
              expected_binding_sha256=sha(binding))
    if 'expected_criteria_sha256' not in changes:
        kw['expected_criteria_sha256'] = sha(criteria)
    kw.update(changes)
    return select_threshold(rows, policy, binding, criteria, **kw)


@pytest.mark.parametrize('choice', [False, True])
def test_prespecified_highest_coverage_then_conservative_tie_break(choice):
    f = fixture(choice)
    result = select(f)
    assert result['selected_threshold'] == .85
    assert result['status'] == 'candidate_for_research'
    assert result['clinical_eligible'] is False
    assert result['confirmatory_eligible'] is False
    assert result['selection_partition'] == 'calibration'
    first, second, third, last = result['points']
    assert first['severe_false_accepts'] == 1
    assert 'risk_margin' in first['reasons']
    assert 'severe_false_accept_margin' in first['reasons']
    assert second['eligible'] and third['eligible']
    assert third['severe_coverage'] == .5
    assert third['attempted'] == len(f[0])
    assert last['risk'] is None and not last['eligible']
    assert result == select((list(reversed(f[0])), *f[1:]))


@pytest.mark.parametrize('choice',[False,True])
def test_no_candidate_when_coverage_or_independent_group_support_insufficient(choice):
    f=fixture(choice)
    f[3]['minimum_coverage']=1.
    assert select(f)['selected_threshold'] is None
    assert select(f)['status']=='no_candidate'
    f=fixture(choice); f[3]['minimum_accepted_severe_groups']=4
    assert select(f)['selected_threshold'] is None
    f=fixture(choice); f[3]['minimum_groups']=100
    assert select(f)['selected_threshold'] is None


@pytest.mark.parametrize('overrides,match', [({'expected_policy_sha256':'b'*64},'policy digest'),
    ({'expected_binding_sha256':'b'*64},'binding digest'),
    ({'expected_criteria_sha256':'b'*64},'criteria digest'),
    ({'tuple_sha256':'b'*64},'tuple'), ({'data_class':'public'},'synthetic')])
def test_independent_pins(overrides,match):
    with pytest.raises(ValueError,match=match): select(fixture(),**overrides)


@pytest.mark.parametrize('key,value', [('minimum_groups',1),('minimum_groups',True),
    ('minimum_coverage',-1.),('maximum_risk',1.1),('minimum_severe_coverage',float('nan')),
    ('unexpected',0)])
def test_bad_criteria_rejected(key,value):
    f=fixture(); f[3][key]=value
    with pytest.raises(ValueError,match='criteria'): select(f, expected_criteria_sha256='b'*64)


def test_test_partition_changed_source_and_recomputed_policy_rejected():
    f=fixture(); f[0][0]['split']='test'
    with pytest.raises(ValueError,match='partition'): select(f)
    f=fixture(); f[0][0]['probability']=.2
    with pytest.raises(ValueError,match='calibration'): select(f)
    f=fixture(); f[2]['manifest_sha256']='e'*64
    with pytest.raises(ValueError,match='binding digest'): select(f,expected_binding_sha256=sha(fixture()[2]))
    f=fixture(); f[1]['temperature']=2.
    with pytest.raises(ValueError,match='policy reproduction'): select(f)


def test_binding_denominator_and_unknown_policy_rejected():
    f=fixture(); f[2]['expected_cases']-=1
    with pytest.raises(ValueError,match='binding'): select(f)
    f=fixture(); f[2]['partition']='test'
    with pytest.raises(ValueError,match='binding'): select(f)
    f=fixture(); f[1]['scope']='unknown'
    with pytest.raises(ValueError,match='policy scope'): select(f)


def test_malformed_policy_is_rejected_without_key_error():
    f = fixture()
    del f[1]['thresholds']
    with pytest.raises(ValueError, match='policy fields'):
        select(f)


def bound_fixture(multiclass=False):
    rows, policy, _, criteria = fixture(multiclass)
    probability_field = 'probabilities' if multiclass else 'probability'
    labels = [1, 0] if not multiclass else ['hazard', 'supported']
    test_rows = [dict(id='t1', split='test', group='t1', site='test', target=labels[0]),
                 dict(id='t2', split='test', group='t2', site='test', target=labels[1])]
    all_rows = [dict(id='d1', split='development', group='d1', site='dev', target=labels[0]),
                *rows, *test_rows]
    inputs = {r['id']: {'state': 'synthetic ' + r['id']} for r in all_rows}
    references = {r['id']: r['target'] for r in all_rows}
    rights = dict(status='approved', licence='MIT', evidence='original synthetic fixture')
    data = dict(schema_version='0.1.0', dataset_id='threshold-fixture', kind='synthetic',
                source='original synthetic fixture', revision='b'*40, sha256=sha(inputs), rights=rights,
                reference=dict(kind='deterministic_oracle', revision='b'*40, sha256=sha(references)),
                grouping_keys=['family','site'], rows=[dict(id=r['id'], split=r['split'],
                    groups=dict(family=r['group'],site=r['site'])) for r in all_rows])
    ledger = dict(dataset_id=data['dataset_id'], revision=data['revision'], data_sha256=sha(inputs),
                  reference_sha256=sha(references), scope='synthetic_software_only', rights=rights,
                  reference_origin='original synthetic reference', exposure='published_fixture_not_confirmatory',
                  required_groups=['family','site'], temporal_order=False)
    records = [dict(id=r['id'], status=r['status'], request_sha256=request_identity(r['id'],inputs[r['id']],TUPLE),
                    **{probability_field:r[probability_field]}) for r in rows]
    # At the selected .85 threshold both attempts score, one deliberate severe error.
    test_probs = [dict(supported=.95,unknown=.01,hazard=.04),dict(supported=.95,unknown=.01,hazard=.04)] if multiclass else [.05,.05]
    test_records = [dict(id=r['id'],status='scored',request_sha256=request_identity(r['id'],inputs[r['id']],TUPLE),
                         **{probability_field:p}) for r,p in zip(test_rows,test_probs)]
    pins = dict(tuple_sha256=TUPLE, probability_field=probability_field, data_class='synthetic',
                expected_manifest_sha256=sha(data), expected_ledger_sha256=sha(ledger))
    cal = bind_partition(data,inputs,references,ledger,records,partition='calibration',
                         expected_records_sha256=sha(records),**pins)
    pins.update(expected_calibration_records_sha256=sha(records),expected_test_records_sha256=sha(test_records),
                expected_policy_sha256=sha(policy),expected_calibration_binding_sha256=sha(cal['receipt']))
    return (data, inputs, references, ledger, records, test_records, policy), criteria, cal, pins


def freeze_bound_selection(f):
    args, criteria, cal, pins = f
    return select_threshold(cal['rows'],args[-1],cal['receipt'],criteria,tuple_sha256=TUPLE,data_class='synthetic',
                            expected_policy_sha256=pins['expected_policy_sha256'],
                            expected_binding_sha256=pins['expected_calibration_binding_sha256'],expected_criteria_sha256=sha(criteria))


def bound_report(f, selection=None, **changes):
    args, criteria, _, pins = f
    selection = freeze_bound_selection(f) if selection is None else selection
    kw = dict(pins,expected_selection_sha256=sha(selection),expected_criteria_sha256=sha(criteria))
    kw.update(changes)
    return evaluate_selected(*args, criteria, selection, **kw)


@pytest.mark.parametrize('multiclass',[False,True])
def test_test_outcomes_cannot_reselect_frozen_threshold(multiclass):
    f=bound_fixture(multiclass); selection=freeze_bound_selection(f)
    result=bound_report(f,selection)
    assert result['test_evaluated'] and result['clinical_eligible'] is False
    assert result['selected_test_point']['threshold']==.85
    assert result['selected_test_point']['errors']==1
    assert result['selected_test_point']['severe_false_accepts']==1
    assert result['selected_test_point']['risk']==.5
    f[0][5].clear()
    new=bound_report(f,selection,expected_test_records_sha256=sha([]))
    assert new['selected_test_point']['threshold']==.85
    assert new['selected_test_point']['attempted']==2
    assert new['selected_test_point']['risk'] is None
    assert new['selection_sha256']==result['selection_sha256']
    assert 'risk_coverage' not in new


def test_no_candidate_does_not_score_test_predictions():
    f=bound_fixture(); f[1]['minimum_coverage']=1.
    selection=freeze_bound_selection(f)
    assert selection['selected_threshold'] is None
    f[0][5][0]['probability']='intentionally malformed uninspected test prediction'
    result=bound_report(f,selection)
    assert result['status']=='no_candidate' and not result['test_evaluated']
    assert result['selected_test_point'] is None


def test_re_pinned_false_selection_and_changed_criteria_rejected():
    f=bound_fixture(); selection=freeze_bound_selection(f)
    altered=deepcopy(selection); altered['selected_threshold']=.75
    with pytest.raises(ValueError,match='selection digest'):
        bound_report(f,altered,expected_selection_sha256=sha(selection))
    with pytest.raises(ValueError,match='selection reproduction'):
        bound_report(f,altered)
    f[1]['maximum_risk']=.2
    with pytest.raises(ValueError,match='selection reproduction'):
        bound_report(f,selection)


def test_no_severe_error_direction_cannot_select():
    f=fixture(True)
    rows, policy, binding, criteria=f
    config={k:policy[k] for k in ('temperatures','thresholds','bins','seed','draws','site_disjoint')}
    no_severe=freeze_choice(rows,labels=LABELS,severe_pairs=[],tuple_sha256=TUPLE,data_class='synthetic',**config)
    result=select((rows,no_severe,binding,criteria))
    assert result['status']=='no_candidate'
    assert all(p['severe_coverage'] is None for p in result['points'])


def test_nonobject_policy_rejected():
    rows, _, binding, criteria = fixture()
    with pytest.raises(ValueError, match='policy fields'):
        select((rows, [], binding, criteria))


def test_reproduction_rejects_json_type_aliases():
    f = fixture(); f[1]['temperature'] = True
    with pytest.raises(ValueError, match='policy reproduction'):
        select(f)
    f = bound_fixture(); selection = freeze_bound_selection(f)
    selection['clinical_eligible'] = 0
    with pytest.raises(ValueError, match='selection reproduction'):
        bound_report(f, selection)
