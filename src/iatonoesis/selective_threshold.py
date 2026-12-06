"""Prespecified synthetic calibration-only candidate selection, never live routing."""
from . import selective_assurance as binary
from . import selective_choice as choice
from .run_contracts import canonical_sha256
from .selective_binding import _pinned, bind_partition, evaluate_bound

GROUP_LIMITS = ('minimum_groups', 'minimum_accepted_groups', 'minimum_severe_groups',
                'minimum_accepted_severe_groups')
RATE_LIMITS = ('minimum_coverage', 'minimum_severe_coverage', 'maximum_risk',
               'maximum_severe_false_accept_rate')
POLICY_FIELDS = {'schema_version', 'scope', 'tuple_sha256', 'calibration_sha256',
                 'calibration_counts', 'calibration_ids', 'calibration_groups', 'calibration_sites',
                 'temperatures', 'temperature', 'losses', 'thresholds', 'bins', 'seed', 'draws', 'site_disjoint'}
BINDING_FIELDS = {'partition', 'expected_cases', 'supplied_cases', 'missing_cases',
                  'records_sha256', 'bound_rows_sha256', 'manifest_sha256', 'ledger_sha256'}


def _criteria(criteria):
    if (type(criteria) is not dict or set(criteria) != set(GROUP_LIMITS + RATE_LIMITS)
            or not all(type(criteria[k]) is int and 2 <= criteria[k] <= 2000 for k in GROUP_LIMITS)
            or not all(binary._number(criteria[k]) and 0 <= criteria[k] <= 1 for k in RATE_LIMITS)):
        raise ValueError('invalid prespecified criteria')


def select_threshold(rows, policy, binding, criteria, *, tuple_sha256, data_class,
                     expected_policy_sha256, expected_binding_sha256, expected_criteria_sha256):
    """Select by calibration point estimates and group support; no safety guarantee."""
    if data_class != 'synthetic':
        raise ValueError('synthetic inputs only')
    _criteria(criteria)
    _pinned(criteria, expected_criteria_sha256, 'criteria')
    _pinned(policy, expected_policy_sha256, 'policy')
    _pinned(binding, expected_binding_sha256, 'binding')
    if type(policy) is not dict:
        raise ValueError('invalid policy fields')
    if policy.get('scope') not in ('synthetic_binary_assurance', 'synthetic_exclusive_choice'):
        raise ValueError('invalid policy scope')
    fields = POLICY_FIELDS | ({'labels', 'severe_pairs'} if policy['scope'] == 'synthetic_exclusive_choice' else set())
    if set(policy) != fields:
        raise ValueError('invalid policy fields')
    if tuple_sha256 != policy.get('tuple_sha256'):
        raise ValueError('tuple mismatch')
    config = {k: policy[k] for k in ('temperatures', 'thresholds', 'bins', 'seed', 'draws', 'site_disjoint')}
    config.update(tuple_sha256=tuple_sha256, data_class=data_class)
    if policy.get('scope') == 'synthetic_binary_assurance':
        rows = binary._rows(rows, 'calibration')
        reproduced = binary.freeze_calibration(rows, **config)
        def scale(r):
            return binary._scale(r['probability'], policy['temperature']) if r['probability'] is not None else None
        severe = {1}
        count = binary._counts
    else:
        labels, pairs = policy['labels'], policy['severe_pairs']
        rows = choice._rows(rows, 'calibration', labels)
        reproduced = choice.freeze_choice(rows, labels=labels, severe_pairs=pairs, **config)
        def scale(r):
            return choice._scale(r['probabilities'], labels, policy['temperature'])
        severe = {a for a, _ in pairs}
        def count(rs, ps, threshold):
            return choice._counts(rs, ps, threshold, {tuple(p) for p in pairs})
    if canonical_sha256(rows) != policy.get('calibration_sha256'):
        raise ValueError('calibration rows digest mismatch')
    if canonical_sha256(reproduced) != expected_policy_sha256:
        raise ValueError('policy reproduction mismatch')
    if (type(binding) is not dict or set(binding) != BINDING_FIELDS
            or binding['partition'] != 'calibration' or binding['expected_cases'] != len(rows)
            or not all(type(binding[k]) is int and binding[k] >= 0
                       for k in ('expected_cases', 'supplied_cases', 'missing_cases'))
            or binding['supplied_cases'] + binding['missing_cases'] != len(rows)
            or binding['missing_cases'] > sum(r['status'] == 'unavailable' for r in rows)
            or binding['bound_rows_sha256'] != policy['calibration_sha256']
            or not all(binary._digest(binding[k]) for k in ('records_sha256', 'manifest_sha256', 'ledger_sha256'))):
        raise ValueError('invalid calibration binding')
    probs = [scale(r) for r in rows]
    groups = binary._strata(rows, probs, 'group')
    severe_rows = [(r, p) for r, p in zip(rows, probs) if r['target'] in severe]
    severe_groups = binary._strata([r for r, _ in severe_rows], [p for _, p in severe_rows], 'group')
    points = []
    for threshold in policy['thresholds']:
        p = binary._point(count(rows, probs, threshold), threshold)
        accepted_severe = sum(count(*g, threshold)[1] for g in severe_groups.values())
        p.update(groups=len(groups), accepted_groups=sum(count(*g, threshold)[1] > 0 for g in groups.values()),
                 severe_groups=len(severe_groups),
                 accepted_severe_groups=sum(count(*g, threshold)[1] > 0 for g in severe_groups.values()),
                 accepted_severe=accepted_severe,
                 severe_coverage=accepted_severe / p['severe_total'] if p['severe_total'] else None)
        reasons = [k for k in GROUP_LIMITS if p[k.removeprefix('minimum_')] < criteria[k]]
        for key, criterion, reason, low in (
            ('coverage', 'minimum_coverage', 'coverage_margin', True),
            ('severe_coverage', 'minimum_severe_coverage', 'severe_coverage_margin', True),
            ('risk', 'maximum_risk', 'risk_margin', False),
            ('severe_false_accept_rate', 'maximum_severe_false_accept_rate', 'severe_false_accept_margin', False),
        ):
            value = p[key]
            if value is None or (value < criteria[criterion] if low else value > criteria[criterion]):
                reasons.append(reason)
        p.update(reasons=reasons, eligible=not reasons)
        points.append(p)
    candidates = [p for p in points if p['eligible']]
    selected = max(candidates, key=lambda p: (p['coverage'], p['threshold']))['threshold'] if candidates else None
    return dict(schema_version='0.1.0', scope='synthetic_threshold_selection', selection_partition='calibration',
                policy_sha256=expected_policy_sha256, calibration_binding_sha256=expected_binding_sha256,
                criteria_sha256=expected_criteria_sha256, tuple_sha256=tuple_sha256,
                selected_threshold=selected, status='candidate_for_research' if candidates else 'no_candidate',
                points=points, clinical_eligible=False, confirmatory_eligible=False)


def evaluate_selected(data, inputs, references, ledger, calibration_records, test_records, policy,
                      criteria, selection, *, expected_selection_sha256, expected_criteria_sha256,
                      **binding_pins):
    """Reproduce the independently frozen selection; report only its chosen test point."""
    _pinned(selection, expected_selection_sha256, 'selection')
    common = {k: binding_pins[k] for k in ('tuple_sha256', 'probability_field', 'data_class',
                                           'expected_manifest_sha256', 'expected_ledger_sha256')}
    cal = bind_partition(data, inputs, references, ledger, calibration_records, partition='calibration',
                         expected_records_sha256=binding_pins['expected_calibration_records_sha256'], **common)
    reproduced = select_threshold(cal['rows'], policy, cal['receipt'], criteria,
                                  tuple_sha256=common['tuple_sha256'], data_class=common['data_class'],
                                  expected_policy_sha256=binding_pins['expected_policy_sha256'],
                                  expected_binding_sha256=binding_pins['expected_calibration_binding_sha256'],
                                  expected_criteria_sha256=expected_criteria_sha256)
    if canonical_sha256(reproduced) != expected_selection_sha256:
        raise ValueError('selection reproduction mismatch')
    threshold = selection['selected_threshold']
    if threshold is None:
        return dict(status='no_candidate', selection_sha256=expected_selection_sha256,
                    test_evaluated=False, selected_test_point=None, clinical_eligible=False)
    result = evaluate_bound(data, inputs, references, ledger, calibration_records, test_records, policy,
                            **binding_pins)
    point = next(p for p in result['result']['risk_coverage'] if p['threshold'] == threshold)
    return dict(status='research_evaluated', selection_sha256=expected_selection_sha256,
                test_evaluated=True, selected_test_point=point, binding=result['binding'], clinical_eligible=False)
