"""Matched synthetic cost-consequence scenarios, never empirical service savings."""
import json
from itertools import product

from .resource_use import FIELDS, summarize
from .run_contracts import canonical_sha256

DEFAULTS = dict(cases=100, hard_holds=20, candidates=40, manual_seconds=300,
                review_seconds=120, administrator_seconds=60, extra_administrator_seconds=30,
                clinician_minor_per_second=3, administrator_minor_per_second=1,
                compute_minor_per_attempt=10, setup_minor=1000)


def compare(params, *, expected_sha256):
    """Compare all planned cases under authored assumptions and a fixed price context."""
    if (type(params) is not dict or set(params) != set(DEFAULTS)
            or not all(type(v) is int and 0 <= v <= 10**12 for v in params.values())):
        raise ValueError('invalid scenario parameters')
    n, held, candidates = (params[k] for k in ('cases', 'hard_holds', 'candidates'))
    if not 1 <= n <= 2000 or held > n or candidates > n-held:
        raise ValueError('invalid scenario counts')
    if canonical_sha256(params) != expected_sha256:
        raise ValueError('scenario digest mismatch')
    p = params
    eligible = n-held
    manual, review = p['manual_seconds'], p['review_seconds']
    admin, extra = p['administrator_seconds'], p['extra_administrator_seconds']
    clinician_rate, admin_rate = p['clinician_minor_per_second'], p['administrator_minor_per_second']
    compute, setup = p['compute_minor_per_attempt'], p['setup_minor']
    cases = [f'case-{i}' for i in range(n)]
    plan = dict(scope='synthetic_resource_use', experiment_sha256=expected_sha256,
                arms=['conventional', 'assisted'], cases=cases,
                money=dict(currency='AUD', price_year=2026, minor_unit_exponent=2, perspective='provider'))
    records = []

    def add(arm, case, status, clinician, administrator, verification, cost):
        records.append(dict(arm=arm, case=case, status=status,
                            quantities=dict.fromkeys(FIELDS) | dict(clinician_seconds=clinician,
                            administrator_seconds=administrator, verification_seconds=verification,
                            cost_minor=cost)))

    for i, case in enumerate(cases):
        add('conventional', case, 'executed', manual, admin, 0, manual*clinician_rate + admin*admin_rate)
        invoked = i >= held
        candidate = held <= i < held+candidates
        clinician = review if candidate else manual
        administrator = admin + (extra if invoked else 0)
        cost = clinician*clinician_rate + administrator*admin_rate + (compute if invoked else 0)
        add('assisted', case, 'executed' if candidate else 'abstained' if invoked else 'held',
            clinician, administrator, review if candidate else 0, cost)
    add('conventional', None, 'executed', 0, 0, 0, 0)
    add('assisted', None, 'executed', 0, 0, 0, setup)
    report = summarize(plan, records, expected_plan_sha256=canonical_sha256(plan),
                       expected_records_sha256=canonical_sha256(records), evidence_kind='synthetic_scenario')
    a = report['arms']['assisted']['totals_including_setup']
    c = report['arms']['conventional']['totals_including_setup']
    delta = {k: a[k]-c[k] if a[k] is not None and c[k] is not None else None for k in FIELDS}
    overhead = eligible*(extra*admin_rate+compute)+setup
    gain = (manual-review)*clinician_rate
    required = (overhead+gain-1)//gain if gain > 0 else 0 if overhead == 0 else None
    if required is not None and required > eligible:
        required = None
    return dict(scope='synthetic_cost_consequence', scenario_sha256=expected_sha256, assumptions=dict(p),
                conventional=c, assisted=a, incremental=delta, money=report['money'],
                assisted_workflow=dict(planned=n, manual_reviews=n-candidates, candidate_reviews=candidates,
                    hard_holds=held, assumed_model_attempts=eligible, residual_fallbacks=eligible-candidates),
                break_even_candidates=required, clinical_outcomes=None, clinical_eligible=False,
                resource_receipt_sha256=canonical_sha256(report))


def sensitivity():
    """Fixed grid of illustrative assumptions; range is not a confidence interval."""
    scenarios = []
    for count, review, compute in product((0,20,40,60,80), (60,120,360), (0,10,100)):
        p = dict(DEFAULTS, candidates=count, review_seconds=review, compute_minor_per_attempt=compute)
        scenarios.append(compare(p, expected_sha256=canonical_sha256(p)))
    deltas = [s['incremental']['cost_minor'] for s in scenarios]
    return dict(schema_version='0.1.0', scope='synthetic_cost_consequence_sensitivity', scenarios=scenarios,
                incremental_cost_minor_range=[min(deltas),max(deltas)], clinical_eligible=False,
                limitations=['Authored scenario inputs, not measured prices, performance or workforce savings.',
                             'Every candidate receives human review; fallback and hard holds retain manual review.',
                             'Verification overlaps clinician time; unknown clinical outcomes, transport and compute duration.',
                             'Sensitivity range is not a confidence interval; no clinical equivalence or adoption claim.'])


if __name__ == '__main__':
    print(json.dumps(sensitivity(), sort_keys=True, indent=2, allow_nan=False))
