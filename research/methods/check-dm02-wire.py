"""Opt-in DM02 shape probe against the exact consumer schema, never a route."""
import argparse
import copy
import hashlib
import importlib.metadata
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_BLOB = '60bf5e16ea04404ba53bea86583fa11aa40bff48'
CONSUMER = '01fdbfbdea95e68ad1d5358164fdc224ac25a11f'


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'),
                     ensure_ascii=False, allow_nan=False).encode()
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def fixtures():
    """Invented envelopes only: not provider output or a capability receipt."""
    common = dict(schema_version='decision-models/0.1')
    capability = dict(common, message_type='capability', provider_id='fixture-provider',
                      model_id='fixture-no-model', model_revision='fixture', weight_hash=None,
                      tokenizer_hash=None, runtime_id='fixture-not-installed', runtime_revision='fixture',
                      precision='fixture', device_profile_hash=None, candidate_state='contract_tested',
                      supported=[dict(kind='choice', modality='text', multiple=False)],
                      limits=dict(max_questions=1, max_candidates=3, max_regions=1,
                                  max_payload_bytes=4096, timeout_seconds=10),
                      privacy=dict(allowed_modes=['fully_local'], allowed_data_classes=['synthetic'],
                                   remote_code=False, external_inference=False, telemetry='disabled'),
                      measurement_receipt_hash=None)
    identity = dict(request_id='fixture-request', task_id='fixture-task',
                    task_spec_hash=digest('fixture-task'), case_id='fixture-case', view_id='fixture-view',
                    view_hash='sha256:' + hashlib.sha256(b'fictional source').hexdigest(),
                    source_manifest_hash=digest(['fixture-source']), capability_receipt_hash=digest(capability))
    candidates = [dict(candidate_id=label, description=label) for label in ('supported', 'unknown', 'hazard')]
    request = dict(common, **identity, message_type='request', privacy_mode='fully_local',
                   data_class='synthetic', compartment_id='fixture-compartment', source_anchor_ids=['fixture-anchor'],
                   questions=[dict(kind='choice', question_id='fixture-q', instruction_id='fixture-instruction',
                                   instruction_hash=digest('fixture-instruction'), multiple=False,
                                   candidates=candidates, candidate_set_hash=digest(candidates))],
                   operation=dict(operation_id='fixture-operation', idempotency_key='fixture-key',
                                  timeout_seconds=10, deadline_monotonic_ns=100))
    result = dict(common, **identity, message_type='result', status='ok', authority_label='advisory_candidate',
                  answers=[dict(question_id='fixture-q', kind='choice', status='ok',
                                output=dict(kind='choice', multiple=False, probabilities=dict(supported=.8, unknown=.1, hazard=.1),
                                            selected_ids=['supported']),
                                native=dict(raw_response_hash=None, semantics='synthetic fixture'),
                                calibration=dict(calibrator_hash=None, calibrated_probabilities=None))],
                  usage=dict(elapsed_ms=None, retries=0, input_tokens=None, output_tokens=None),
                  policy=dict(policy_hash=digest('fixture-policy'), disposition='abstain', reasons=['fixture-only']))
    timeout = copy.deepcopy(result)
    timeout['status'] = timeout['answers'][0]['status'] = 'timeout'
    timeout['answers'][0]['output'] = None
    return dict(request=request, result=result, capability=capability, timeout=timeout)


def mutation(record, path, value):
    changed = copy.deepcopy(record)
    parent = changed
    for key in path[:-1]:
        parent = parent[key]
    parent[path[-1]] = value
    return changed


def probe(schema_path):
    with Path(schema_path).open('rb') as handle:
        raw = handle.read(65537)
    blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    if len(raw) > 65536 or blob != SCHEMA_BLOB:
        raise ValueError('exact pinned consumer schema required')
    schema = json.loads(raw)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    records = fixtures()
    positive = {name: validator.is_valid(record) for name, record in records.items()}
    assert all(positive.values())
    invalid = [
        ('wrong_version', 'request', ['schema_version'], 'decision-models/0.2'),
        ('wrong_authority', 'result', ['authority_label'], 'approved'),
        ('wrong_disposition', 'result', ['policy', 'disposition'], 'approved'),
        ('external_inference', 'capability', ['privacy', 'external_inference'], True),
        ('remote_code', 'capability', ['privacy', 'remote_code'], True),
        ('timeout_out_of_bounds', 'request', ['operation', 'timeout_seconds'], 121),
        ('retry_out_of_bounds', 'result', ['usage', 'retries'], 2),
        ('bad_probability', 'result', ['answers', 0, 'output', 'probabilities', 'hazard'], -1),
        ('failed_with_output', 'result', ['answers', 0, 'status'], 'timeout'),
        ('bad_hash_prefix', 'request', ['view_hash'], 'a'*64),
        ('unknown_wire_field', 'request', ['gold'], 'forbidden'),
    ]
    rejected = {name: not validator.is_valid(mutation(records[record], path, value))
                for name, record, path, value in invalid}
    missing = copy.deepcopy(records['result'])
    del missing['answers'][0]['calibration']['calibrator_hash']
    rejected['missing_calibration_field'] = not validator.is_valid(missing)
    assert all(rejected.values())
    # These intentionally pass shape. They require the consumer semantic validator.
    gaps = [
        ('wrong_case_binding', 'result', ['case_id'], 'different-case'),
        ('wrong_candidate', 'result', ['answers', 0, 'output', 'selected_ids'], ['outside-set']),
        ('unnormalized_mass', 'result', ['answers', 0, 'output', 'probabilities'], dict(supported=.8, unknown=.8, hazard=.8)),
        ('partial_calibration_binding', 'result', ['answers', 0, 'calibration', 'calibrator_hash'], digest('fixture-calibrator')),
        ('duplicate_candidate_id', 'request', ['questions', 0, 'candidates', 1, 'candidate_id'], 'supported'),
    ]
    shape_only = {name: validator.is_valid(mutation(records[record], path, value))
                  for name, record, path, value in gaps}
    assert all(shape_only.values())
    return dict(schema_version='0.1.0', scope='synthetic_shape_probe_only', consumer_commit=CONSUMER,
                consumer_schema_git_blob=blob, schema_sha256=hashlib.sha256(raw).hexdigest(),
                jsonschema_version=importlib.metadata.version('jsonschema'), positive_shapes=positive,
                invalid_shapes_rejected=rejected, semantic_negative_controls_schema_valid=shape_only,
                semantic_validation_executed=False, dispatch_executed=False, provider_calls=0,
                route_eligible=False, fixture_digest=digest(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('schema', type=Path, help='Exact pinned local rcagent schema file')
    args = parser.parse_args()
    print(json.dumps(probe(args.schema), sort_keys=True, indent=2))
