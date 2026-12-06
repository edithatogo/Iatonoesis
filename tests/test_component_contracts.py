import copy

import pytest

from iatonoesis.component_contracts import validate_request, validate_result, upstream_gate


def request(**changes):
    value = dict(schema_version='0.1.0', kind='component_request',
                 claim_boundary='synthetic_only', case_id='case-1',
                 request_id='route-1', component='router',
                 required={'reader': 'read-1'}, payload={'query': 'fixture'})
    return value | changes


def upstream(**changes):
    value = dict(schema_version='0.1.0', kind='component_result',
                 claim_boundary='synthetic_only', case_id='case-1',
                 request_id='read-1', component='reader', status='executed',
                 payload={'fields': []}, reason=None)
    return value | changes


def test_valid_exchange_and_empty_result_are_not_abstention():
    req = request()
    validate_request(req)
    assert upstream_gate(req, [upstream(payload={})]) is None
    validate_result(upstream(component='router', request_id='route-1', payload={}), req)


@pytest.mark.parametrize('field,value', [
    ('schema_version', '0.2.0'), ('kind', 'component_result'),
    ('claim_boundary', 'clinical'), ('case_id', ''), ('request_id', 3),
    ('component', None), ('required', []), ('required', {'router': 'read-1'}),
    ('required', {'reader': 'route-1'}), ('required', {'reader': 'x', 'tagger': 'x'}),
    ('required', {'reader': ''}), ('payload', None), ('payload', {'x': float('nan')}),
    ('payload', {1: 'x'}), ('payload', {'x': (1, 2)}), ('extra', True),
])
def test_reject_invalid_request(field, value):
    with pytest.raises(ValueError):
        validate_request(request(**{field: value}))


@pytest.mark.parametrize('field,value', [
    ('schema_version', '0.2.0'), ('kind', 'component_request'),
    ('claim_boundary', 'clinical'), ('case_id', 'other'),
    ('request_id', 'old-read'), ('component', 'tagger'),
    ('status', 'unknown'), ('payload', None), ('payload', {'x': float('inf')}),
    ('reason', 'ambiguous executed result'), ('extra', True),
])
def test_reject_invalid_or_misbound_upstream(field, value):
    with pytest.raises(ValueError):
        upstream_gate(request(), [upstream(**{field: value})])


@pytest.mark.parametrize('state', ['abstained', 'failed', 'unavailable', 'skipped'])
def test_nonexecuted_upstream_propagates_without_payload(state):
    req = request()
    held = upstream_gate(req, [upstream(status=state, payload=None, reason='fixture')])
    validate_result(held, req)
    assert held['status'] == 'abstained'
    assert held['payload'] is None
    assert held['reason'] == f'upstream:reader:{state}'


@pytest.mark.parametrize('changes', [{'status': 'abstained'}, {'status': 'failed', 'payload': None},
                                     {'status': 'unavailable', 'reason': 'why'}])
def test_nonexecuted_result_cannot_carry_value_or_omit_reason(changes):
    with pytest.raises(ValueError):
        upstream_gate(request(), [upstream(**changes)])


def test_missing_and_multiple_holds_are_deterministic():
    req = request(required={'tagger': 'tag-1', 'reader': 'read-1'})
    bad = upstream(status='failed', payload=None, reason='fixture')
    tag = upstream(component='tagger', request_id='tag-1', status='skipped', payload=None, reason='fixture')
    assert upstream_gate(req, [])['reason'] == 'upstream:reader:missing;upstream:tagger:missing'
    assert upstream_gate(req, [bad, tag]) == upstream_gate(req, [tag, bad])
    assert upstream_gate(req, [bad, tag])['reason'] == 'upstream:reader:failed;upstream:tagger:skipped'


def test_duplicate_undeclared_and_invalid_collections_rejected():
    for results in ([upstream(), upstream()], [upstream(component='tagger')], None, {}):
        with pytest.raises(ValueError):
            upstream_gate(request(), results)


def test_no_upstream_dependencies_is_ready_and_no_input_mutation():
    req = request(required={}, payload={'nested': [{'ok': True}, None, 1, 2.5]})
    original = copy.deepcopy(req)
    assert upstream_gate(req, []) is None
    assert req == original


def test_result_binding_to_exact_request():
    req = request()
    with pytest.raises(ValueError):
        validate_result(upstream(), req)
    with pytest.raises(ValueError):
        validate_result(upstream(component='router', request_id='route-1'), request(schema_version='2'))


@pytest.mark.parametrize('value', [None, [], 'not an envelope'])
def test_reject_nonobject_envelopes(value):
    with pytest.raises(ValueError):
        validate_request(value)
    with pytest.raises(ValueError):
        upstream_gate(request(), [value])


def test_cyclic_payload_is_rejected():
    payload = {}
    payload['self'] = payload
    with pytest.raises(ValueError):
        validate_request(request(payload=payload))


def test_abstention_propagates_across_two_component_boundaries():
    route = upstream_gate(request(), [])
    verify = request(component='verifier', request_id='verify-1', required={'router': 'route-1'})
    held = upstream_gate(verify, [route])
    validate_result(held, verify)
    assert held['reason'] == 'upstream:router:abstained'
    assert held['payload'] is None
