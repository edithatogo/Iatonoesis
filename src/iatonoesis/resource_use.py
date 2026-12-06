"""T12 synthetic resource-use ledger; no clinical collection or implied savings."""
import re
from time import perf_counter_ns, process_time_ns

from .run_contracts import canonical_sha256

FIELDS = ('clinician_seconds', 'administrator_seconds', 'verification_seconds',
          'wall_ns', 'cpu_ns', 'cost_minor', 'transport_metres', 'transport_seconds')
STATUSES = ('executed', 'failed', 'skipped', 'unavailable', 'held', 'abstained', 'invalid')
COMPUTE = {'wall_ns', 'cpu_ns'}


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _id(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_.:-]{1,96}', value) is not None


def _digest(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def _quantity(value):
    return type(value) is int and 0 <= value <= 10**18


def summarize(plan, records, *, expected_plan_sha256, expected_records_sha256, evidence_kind):
    """Keep every planned arm/case; missing quantities never become zero costs.

    Setup is one separate record per arm, not multiplied across cases. Sums of
    per-attempt elapsed durations are workload, not parallel makespan. Human
    and monetary quantities are authored scenarios only, not observations.
    """
    _require(evidence_kind in ('synthetic_scenario', 'observed_compute'), 'invalid evidence kind')
    _require(type(plan) is dict and set(plan) == {'scope', 'experiment_sha256', 'arms', 'cases', 'money'}
             and plan['scope'] == 'synthetic_resource_use' and _digest(plan['experiment_sha256']), 'invalid plan fields')
    for key, limit in (('arms', 16), ('cases', 2000)):
        ids = plan[key]
        _require(type(ids) is list and 1 <= len(ids) <= limit and all(_id(x) for x in ids)
                 and len(ids) == len(set(ids)), 'invalid plan identities')
    money = plan['money']
    _require(type(money) is dict and set(money) == {'currency', 'price_year', 'minor_unit_exponent', 'perspective'}
             and isinstance(money['currency'], str) and re.fullmatch('[A-Z]{3}', money['currency'])
             and type(money['price_year']) is int and 1900 <= money['price_year'] <= 2100
             and type(money['minor_unit_exponent']) is int and 0 <= money['minor_unit_exponent'] <= 4
             and money['perspective'] in ('provider', 'patient', 'health_system', 'societal'), 'invalid money context')
    _require(_digest(expected_plan_sha256) and canonical_sha256(plan) == expected_plan_sha256, 'plan digest mismatch')
    arms, cases = plan['arms'], plan['cases']
    _require(type(records) is list and len(records) <= len(arms)*(len(cases)+1), 'invalid record bound')
    seen = {}
    for row in records:
        _require(type(row) is dict and set(row) == {'arm', 'case', 'status', 'quantities'}, 'invalid record fields')
        _require(row['arm'] in arms and (row['case'] is None or row['case'] in cases), 'record outside plan')
        key = row['arm'], row['case']
        _require(key not in seen, 'duplicate resource identity')
        _require(row['status'] in STATUSES, 'invalid resource status')
        q = row['quantities']
        _require(type(q) is dict and set(q) == set(FIELDS), 'invalid quantity fields')
        _require(all(v is None or _quantity(v) for v in q.values()), 'invalid quantity')
        if evidence_kind == 'observed_compute':
            _require(all(q[k] is None for k in FIELDS if k not in COMPUTE), 'observed compute only')
        seen[key] = row
    _require(_digest(expected_records_sha256) and canonical_sha256(records) == expected_records_sha256,
             'records digest mismatch')
    results = {}
    for arm in arms:
        attempts = [seen.get((arm, case)) for case in cases]
        setup = seen.get((arm, None))
        metrics, totals = {}, {}
        for field in FIELDS:
            values = [r['quantities'][field] for r in attempts if r is not None and r['quantities'][field] is not None]
            n = len(values)
            total = sum(values) if n else None
            complete = total if n == len(cases) else None
            metrics[field] = dict(observed=n, missing=len(cases)-n, observed_sum=total, complete_total=complete)
            start = setup['quantities'][field] if setup is not None else None
            totals[field] = complete + start if complete is not None and start is not None else None
        statuses = [r['status'] if r is not None else 'missing' for r in attempts]
        results[arm] = dict(planned_attempts=len(cases), recorded_attempts=sum(r is not None for r in attempts),
                            statuses={k: statuses.count(k) for k in (*STATUSES, 'missing')}, attempt_metrics=metrics,
                            setup=setup['quantities'] if setup is not None else None,
                            setup_status=setup['status'] if setup is not None else 'missing', totals_including_setup=totals)
    return dict(schema_version='0.1.0', scope=plan['scope'], evidence_kind=evidence_kind,
                plan_sha256=expected_plan_sha256, records_sha256=expected_records_sha256,
                experiment_sha256=plan['experiment_sha256'], money=money, arms=results,
                clinical_eligible=False)


def measure_compute(arm, case, operation, *, wall_clock=perf_counter_ns, cpu_clock=process_time_ns):
    """Measure synchronous local synthetic operation; retain failure cost, not error text."""
    _require(_id(arm) and (case is None or _id(case)), 'invalid measurement identity')
    wall_start, cpu_start = wall_clock(), cpu_clock()
    status = 'executed'
    try:
        operation()
    except Exception:
        status = 'failed'
    wall_end, cpu_end = wall_clock(), cpu_clock()
    _require(all(type(x) is int for x in (wall_start, cpu_start, wall_end, cpu_end)), 'invalid clock')
    wall, cpu = wall_end-wall_start, cpu_end-cpu_start
    _require(_quantity(wall) and _quantity(cpu), 'invalid clock interval')
    return dict(arm=arm, case=case, status=status, quantities=dict.fromkeys(FIELDS) | dict(wall_ns=wall, cpu_ns=cpu))
