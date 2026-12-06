"""Bind synthetic selective evaluation to independently pinned partitions and attempts."""
from .partition_freeze import audit_freeze
from .run_contracts import canonical_sha256
from .selective_assurance import STATUSES, _digest, evaluate_frozen
from .selective_choice import evaluate_choice


FIELDS = {'id', 'request_sha256', 'status'}


def request_identity(row_id, source, tuple_sha256):
    """Canonical research identity, not a signed provider or raw-byte receipt."""
    if not _digest(tuple_sha256):
        raise ValueError('invalid tuple digest')
    return canonical_sha256(dict(id=row_id, source=source, tuple_sha256=tuple_sha256))


def _pinned(value, expected, name):
    if not _digest(expected) or canonical_sha256(value) != expected:
        raise ValueError(f'{name} digest mismatch')


def bind_partition(data, inputs, references, ledger, records, *, partition,
                   tuple_sha256, probability_field, data_class, expected_manifest_sha256,
                   expected_ledger_sha256, expected_records_sha256):
    """Construct every frozen attempt; obtain labels and groups only from the fixture.

    The caller supplies independent pins, not untrusted output. Missing rows are
    unavailable, never silently dropped. This is an evaluation-only synthetic
    interface, not a transport, broker, permission check or source-admission gate.
    """
    if data_class != 'synthetic':
        raise ValueError('synthetic inputs only')
    if partition not in ('calibration', 'test'):
        raise ValueError('unsupported partition')
    if probability_field not in ('probability', 'probabilities') or not _digest(tuple_sha256):
        raise ValueError('invalid probability field or tuple digest')
    if not isinstance(records, list) or len(records) > 2000:
        raise ValueError('bounded record list required')
    _pinned(data, expected_manifest_sha256, 'manifest')
    _pinned(ledger, expected_ledger_sha256, 'ledger')
    _pinned(records, expected_records_sha256, 'records')
    freeze = audit_freeze(data, inputs, references, ledger)
    if not {'family', 'site'} <= set(data['grouping_keys']):
        raise ValueError('family and site grouping required')
    expected = {r['id']: r for r in data['rows'] if r['split'] == partition}
    if not 1 <= len(expected) <= 2000:
        raise ValueError('bounded nonempty partition required')
    supplied = {}
    for row in records:
        if type(row) is not dict or set(row) != FIELDS | {probability_field}:
            raise ValueError('unexpected record fields')
        key = row['id']
        if not isinstance(key, str) or key not in expected:
            raise ValueError('record outside frozen partition')
        if key in supplied:
            raise ValueError('duplicate record identity')
        if row['request_sha256'] != request_identity(key, inputs[key], tuple_sha256):
            raise ValueError('request identity mismatch')
        if row['status'] not in STATUSES:
            raise ValueError('invalid attempt status')
        if row['status'] != 'scored' and row[probability_field] is not None:
            raise ValueError('non-scored row must not contain probabilities')
        supplied[key] = row
    rows = []
    for key, row in sorted(expected.items()):
        record = supplied.get(key)
        rows.append(dict(id=key, split=partition, group=row['groups']['family'],
                         site=row['groups']['site'], target=references[key],
                         status=record['status'] if record is not None else 'unavailable',
                         **{probability_field: record[probability_field] if record is not None else None}))
    return dict(rows=rows, receipt=dict(partition=partition, expected_cases=len(expected),
                supplied_cases=len(supplied), missing_cases=len(expected)-len(supplied),
                records_sha256=expected_records_sha256, bound_rows_sha256=canonical_sha256(rows),
                manifest_sha256=freeze['manifest_sha256'], ledger_sha256=freeze['ledger_sha256']))


def evaluate_bound(data, inputs, references, ledger, calibration_records, test_records, policy, *,
                   tuple_sha256, probability_field, data_class, expected_manifest_sha256,
                   expected_ledger_sha256, expected_calibration_records_sha256,
                   expected_test_records_sha256, expected_policy_sha256, expected_calibration_binding_sha256):
    """Rebind both partitions and verify the exact frozen calibration before scoring."""
    _pinned(policy, expected_policy_sha256, 'policy')
    if tuple_sha256 != policy.get('tuple_sha256'):
        raise ValueError('tuple mismatch')
    common = dict(tuple_sha256=tuple_sha256, probability_field=probability_field,
                  data_class=data_class, expected_manifest_sha256=expected_manifest_sha256,
                  expected_ledger_sha256=expected_ledger_sha256)
    cal = bind_partition(data, inputs, references, ledger, calibration_records,
                         partition='calibration', expected_records_sha256=expected_calibration_records_sha256,
                         **common)
    if cal['receipt']['bound_rows_sha256'] != policy.get('calibration_sha256'):
        raise ValueError('frozen calibration digest mismatch')
    _pinned(cal['receipt'], expected_calibration_binding_sha256, 'calibration binding')
    test = bind_partition(data, inputs, references, ledger, test_records,
                          partition='test', expected_records_sha256=expected_test_records_sha256,
                          **common)
    evaluator = evaluate_frozen if probability_field == 'probability' else evaluate_choice
    result = evaluator(test['rows'], policy, expected_sha256=expected_policy_sha256,
                       tuple_sha256=tuple_sha256, data_class=data_class)
    return dict(result=result, binding=dict(scope='synthetic_binding_only',
                calibration=cal['receipt'], test=test['receipt'],
                policy_sha256=expected_policy_sha256, calibration_binding_sha256=expected_calibration_binding_sha256,
                confirmatory_eligible=False,
                provider_calls=0, dispatch_executed=False))
