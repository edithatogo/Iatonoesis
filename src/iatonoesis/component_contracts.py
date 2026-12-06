"""Synthetic-only component exchange; structural gate, never a dispatcher."""

import math
import re

VERSION = '0.1.0'
IDENTITY = ('case_id', 'request_id', 'component')
COMMON = {'schema_version', 'kind', 'claim_boundary', *IDENTITY}
STATES = {'executed', 'abstained', 'failed', 'unavailable', 'skipped'}


def _identifier(value):
    return type(value) is str and re.fullmatch(r'[A-Za-z0-9_.-]+', value) is not None


def _json_value(value, depth=0):
    if depth > 64:
        return False
    if value is None or type(value) in (str, bool, int):
        return True
    if type(value) is float:
        return math.isfinite(value)
    if type(value) is list:
        return all(_json_value(item, depth + 1) for item in value)
    if type(value) is dict:
        return all(type(key) is str and _json_value(item, depth + 1)
                   for key, item in value.items())
    return False


def _payload(value):
    return type(value) is dict and _json_value(value)


def _envelope(record, kind, fields):
    if type(record) is not dict or set(record) != COMMON | fields:
        raise ValueError('invalid envelope fields')
    if record['schema_version'] != VERSION or record['kind'] != kind:
        raise ValueError('incompatible component schema or kind')
    if record['claim_boundary'] != 'synthetic_only':
        raise ValueError('synthetic component exchange only')
    if not all(_identifier(record[key]) for key in IDENTITY):
        raise ValueError('invalid component identity')


def validate_request(request):
    """Validate exact version, synthetic scope, request identity and dependencies."""
    _envelope(request, 'component_request', {'required', 'payload'})
    required = request['required']
    if (type(required) is not dict
            or not all(_identifier(k) and _identifier(v) for k, v in required.items())
            or request['component'] in required
            or request['request_id'] in required.values()
            or len(set(required.values())) != len(required)):
        raise ValueError('invalid required upstream identities')
    if not _payload(request['payload']):
        raise ValueError('invalid request payload')


def _result_shape(result):
    _envelope(result, 'component_result', {'status', 'payload', 'reason'})
    state = result['status']
    if type(state) is not str or state not in STATES:
        raise ValueError('invalid component status')
    if state == 'executed':
        if not _payload(result['payload']) or result['reason'] is not None:
            raise ValueError('executed result must have payload and no reason')
    elif (result['payload'] is not None or type(result['reason']) is not str
          or not result['reason'].strip()):
        raise ValueError('nonexecuted result must have reason and no payload')


def validate_result(result, request):
    """Bind a well-formed result to its exact originating request identity."""
    validate_request(request)
    _result_shape(result)
    if any(result[key] != request[key] for key in IDENTITY):
        raise ValueError('result identity mismatch')


def upstream_gate(request, upstream):
    """Return an explicit abstention on a missing/nonexecuted required input.

    None means structurally ready for synthetic research, not permission to run.
    Malformed, duplicate, undeclared or misbound inputs raise before readiness.
    """
    validate_request(request)
    if type(upstream) is not list:
        raise ValueError('upstream results must be a list')
    required = request['required']
    seen = {}
    for result in upstream:
        _result_shape(result)
        component = result['component']
        if (component not in required or component in seen
                or result['case_id'] != request['case_id']
                or result['request_id'] != required[component]):
            raise ValueError('undeclared, duplicate or misbound upstream result')
        seen[component] = result['status']
    holds = [f'upstream:{component}:{seen.get(component, "missing")}'
             for component in sorted(required) if seen.get(component) != 'executed']
    if not holds:
        return None
    return dict(schema_version=VERSION, kind='component_result',
                claim_boundary='synthetic_only',
                **{key: request[key] for key in IDENTITY}, status='abstained',
                payload=None, reason=';'.join(holds))
