"""Opt-in synthetic probe of the exact rcagent DM02 implementation, never a route."""
import argparse
import copy
import hashlib
import importlib.metadata
import json
import platform
import runpy
import sys
from dataclasses import replace
from pathlib import Path

CONSUMER = '01fdbfbdea95e68ad1d5358164fdc224ac25a11f'
PINS = {
    'tools/__init__.py': '7f31a9a7b3da955952591983d43fc6de5c54efb1',
    'tools/decision_model_contracts.py': '9d2232a90a0a184fc84a3ae88daadebd3806d458',
    'tools/evidence_core.py': 'e2e6b61d5217b30023f48009e98c30b578a63b36',
    'tools/evidence_ports.py': '0bb04b44aabb93c8eb1c23c0bb7a47caf8384095',
    'tools/json_shapes.py': '28e4f7f93deb7ebbdd806e9d37c547d385f99740',
    'conductor/schemas/decision-models-0.1.schema.json': '60bf5e16ea04404ba53bea86583fa11aa40bff48',
    'pyproject.toml': '9c59f393fc5cd9a8977b8a83c0726f1684d0450c',
    'uv.lock': '02114a577cfe6aacfaad2bd2ff3c9c5c9726526f',
}
WIRE_BLOB = '58d9f626d74ae8c61db9c11a3db4e7b87052d298'


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def git_blob(path):
    require(path.is_file() and not path.is_symlink(), 'missing or linked pinned file')
    raw = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def digest(value):
    return 'sha256:' + hashlib.sha256(json.dumps(
        value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
        allow_nan=False).encode()).hexdigest()


def probe(root):
    root = root.resolve(strict=True)
    for path, pin in PINS.items():
        require(git_blob(root / path) == pin, 'consumer blob mismatch: ' + path)
    wire = Path(__file__).with_name('check-dm02-wire.py')
    require(git_blob(wire) == WIRE_BLOB, 'producer wire fixture mismatch')
    records = runpy.run_path(str(wire))['fixtures']()
    # Only import the actual reviewed consumer implementation after source verification.
    require('tools' not in sys.modules, 'consumer namespace already loaded')
    sys.path.insert(0, str(root))
    from tools import decision_model_contracts as dm
    from tools.evidence_core import fingerprint

    require(Path(dm.__file__).resolve() == root / 'tools/decision_model_contracts.py',
            'unexpected imported consumer')
    request, capability = records['request'], records['capability']
    raw = b'fictional source'
    view_hash = 'sha256:' + hashlib.sha256(raw).hexdigest()
    candidate_definition = [dict(candidate_id=x, description=x)
                            for x in ('supported', 'unknown', 'hazard')]
    anchor = dm.SourceAnchor(anchor_id='fixture-anchor', source_id='fixture-source',
                             case_id='fixture-case', view_id='fixture-view',
                             source_hash=view_hash, raw_bytes=raw,
                             start_byte=0, end_byte=len(raw))
    # Independently specify broker context rather than trusting request assertions.
    ctx = dm.ContractContext(
        task_id='fixture-task', task_spec_hash=digest('fixture-task'),
        case_id='fixture-case', view_id='fixture-view', view_hash=view_hash,
        view_bytes=raw, source_manifest_hash=digest(['fixture-source']),
        privacy_mode='fully_local', data_class='synthetic',
        compartment_id='fixture-compartment',
        instructions={'fixture-instruction': digest('fixture-instruction')},
        questions={'fixture-q': 'choice'}, anchors={'fixture-anchor': anchor},
        policy_hash=digest('fixture-policy'), now_monotonic_ns=1,
        trusted_candidate_sets={'fixture-q': digest(candidate_definition)},
    )
    require(fingerprint(candidate_definition) == digest(candidate_definition),
            'ordered candidate hash domain mismatch')
    require(fingerprint(capability) == request['capability_receipt_hash'],
            'capability digest mismatch')

    result = copy.deepcopy(records['result'])
    result['policy']['disposition'] = 'candidate_for_review'
    positives, negatives, controls = {}, {}, {}

    def positive(name, errors):
        require(not errors, name + ': ' + ','.join(errors))
        positives[name] = True

    def negative(name, errors, code):
        require(code in errors, name + ': ' + ','.join(errors))
        negatives[name] = code

    positive('capability', dm.validate_capability(capability))
    positive('choice_request', dm.validate_request(request, ctx, capability))
    positive('choice_result', dm.validate_result(result, request, ctx, capability))
    positive('timeout_abstains', dm.validate_result(records['timeout'], request, ctx, capability))

    calibrator = digest('fixture-calibrator')
    calibrated_ctx = replace(ctx, calibration_required=True, calibrator_hash=calibrator)
    adjusted = copy.deepcopy(result)
    adjusted['answers'][0]['calibration'] = {
        'calibrator_hash': calibrator,
        'calibrated_probabilities': dict(supported=.7, unknown=.2, hazard=.1)}
    positive('bound_calibrated_choice', dm.validate_result(adjusted, request, calibrated_ctx, capability))
    hold = copy.deepcopy(result)
    hold['policy']['disposition'] = 'abstain'
    positive('missing_calibration_abstains', dm.validate_result(hold, request, calibrated_ctx, capability))
    for flag in ('hard_review', 'source_conflict'):
        review = copy.deepcopy(result)
        review['policy']['disposition'] = 'escalate'
        positive(flag + '_escalates', dm.validate_result(review, request, replace(ctx, **{flag: True}), capability))
        negative(flag + '_override', dm.validate_result(result, request, replace(ctx, **{flag: True}), capability),
                 'policy.disposition_override')

    for name, field, value, code in (
        ('wrong_case', 'case_id', 'other-case', 'result.identity.case_id'),
        ('wrong_view', 'view_id', 'other-view', 'result.identity.view_id'),
        ('wrong_task_hash', 'task_spec_hash', digest('different task'), 'result.identity.task_spec_hash'),
    ):
        changed = dict(result, **{field: value})
        negative(name, dm.validate_result(changed, request, ctx, capability), code)

    for name, field, value, code in (
        ('outside_candidate', 'selected_ids', ['outside'], 'choice.candidate_set'),
        ('empty_exclusive_selection', 'selected_ids', [], 'choice.exclusive_selection'),
        ('nonunit_exclusive_mass', 'probabilities', dict(supported=.8, unknown=.8, hazard=.8), 'choice.exclusive_mass'),
    ):
        changed = copy.deepcopy(result)
        changed['answers'][0]['output'][field] = value
        negative(name, dm.validate_result(changed, request, ctx, capability), code)

    changed = copy.deepcopy(result)
    changed['answers'][0]['calibration']['calibrator_hash'] = calibrator
    negative('partial_calibration_binding', dm.validate_result(changed, request, calibrated_ctx, capability),
             'calibration.partial_binding')
    changed = copy.deepcopy(adjusted)
    changed['answers'][0]['calibration']['calibrator_hash'] = digest('old-calibrator')
    negative('stale_calibrator', dm.validate_result(changed, request, calibrated_ctx, capability),
             'calibration.stale_binding')
    changed = copy.deepcopy(adjusted)
    changed['answers'][0]['calibration']['calibrated_probabilities'] = dict(supported=.8, unknown=.8, hazard=.8)
    negative('calibration_mass', dm.validate_result(changed, request, calibrated_ctx, capability),
             'calibration.exclusive_mass')
    negative('missing_calibration_override', dm.validate_result(result, request, calibrated_ctx, capability),
             'policy.disposition_override')

    changed = copy.deepcopy(request)
    changed['questions'][0]['candidates'][1]['candidate_id'] = 'supported'
    negative('duplicate_candidate', dm.validate_request(changed, ctx, capability), 'choice.duplicate_candidate')
    changed = copy.deepcopy(request)
    changed['questions'][0]['candidates'].reverse()
    changed['questions'][0]['candidate_set_hash'] = digest(changed['questions'][0]['candidates'])
    negative('reordered_untrusted_candidates', dm.validate_request(changed, ctx, capability),
             'choice.untrusted_candidate_set')
    controls['idempotency_order_sensitive'] = dm.idempotency_identity(changed) != dm.idempotency_identity(request)
    require(controls['idempotency_order_sensitive'], 'candidate order identity not bound')

    for name, changed_ctx, code in (
        ('privacy_veto', replace(ctx, privacy_veto=True), 'authority.hard_veto'),
        ('authority_veto', replace(ctx, authority_veto=True), 'authority.hard_veto'),
        ('expired_deadline', replace(ctx, now_monotonic_ns=100), 'operation.deadline_expired'),
        ('changed_source_bytes', replace(ctx, view_bytes=b'fictional changed source'), 'identity.trusted_view_bytes'),
        ('unpermitted_anchor', replace(ctx, anchors={'fixture-anchor': replace(anchor, permitted=False)}),
         'source.unpermitted_anchor'),
        ('cross_case_anchor', replace(ctx, anchors={'fixture-anchor': replace(anchor, case_id='other-case')}),
         'source.cross_case_or_view'),
    ):
        negative(name, dm.validate_request(request, changed_ctx, capability), code)

    for name, raw_json in (
        ('duplicate_json', b'{"a":1,"a":2}'),
        ('nan_json', b'{"a":NaN}'),
        ('overflow_json', b'{"a":1e999}'),
    ):
        try:
            dm.strict_decode(raw_json)
        except ValueError:
            controls[name] = True
        else:
            raise RuntimeError(name + ' not rejected')

    for name, flags, expected in (
        ('privacy_before_review', dict(privacy_veto=True, hard_review=True, eligible_continue=True), 'abstain'),
        ('authority_before_review', dict(authority_veto=True, source_conflict=True, eligible_continue=True), 'abstain'),
        ('required_review', dict(hard_review=True, eligible_continue=True), 'escalate'),
        ('source_conflict', dict(source_conflict=True, eligible_continue=True), 'escalate'),
        ('invalid', dict(all_required_valid=False, eligible_continue=True), 'abstain'),
        ('uncalibrated', dict(calibrated=False, eligible_continue=True), 'abstain'),
        ('uncertain', dict(uncertain=True, eligible_continue=True), 'abstain'),
        ('default_candidate', {}, 'candidate_for_review'),
        ('bounded_candidate', dict(eligible_continue=True), 'continue_bounded_step'),
    ):
        controls[name] = dm.gate_disposition(**flags) == expected
        require(controls[name], name + ' disposition mismatch')
    for state in ('candidate', 'contract_tested', 'measured_research', 'task_qualified', 'unavailable', 'withdrawn'):
        controls['route_denied_' + state] = dm.runtime_route_eligible(dict(capability, candidate_state=state), {}) is False
        require(controls['route_denied_' + state], 'unexpected route eligibility')
    return dict(schema_version='0.1.0', scope='synthetic_native_contract_only',
                consumer_commit=CONSUMER, consumer_blobs=PINS, producer_wire_blob=WIRE_BLOB,
                python=platform.python_version(), jsonschema_version=importlib.metadata.version('jsonschema'),
                positive_controls=positives, negative_controls=negatives, other_controls=controls,
                semantic_validation_executed=True, dispatch_executed=False, provider_calls=0,
                route_eligible=False, clinical_eligible=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('consumer', type=Path, help='Pinned, separately staged rcagent checkout')
    args = parser.parse_args()
    print(json.dumps(probe(args.consumer), indent=2, sort_keys=True))
