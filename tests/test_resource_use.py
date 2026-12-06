import hashlib
import json

import pytest

from iatonoesis.resource_use import summarize, measure_compute, FIELDS


def sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def record(arm, case, status='executed', **values):
    return dict(arm=arm, case=case, status=status,
                quantities={**dict.fromkeys(FIELDS), **values})


def fixture():
    plan = dict(scope='synthetic_resource_use', experiment_sha256='a'*64, arms=['rules', 'candidate'], cases=['a', 'b'],
                money=dict(currency='AUD', price_year=2026, minor_unit_exponent=2, perspective='provider'))
    rows = [record('rules', 'a', clinician_seconds=60, administrator_seconds=30,
                   verification_seconds=15, wall_ns=10, cpu_ns=8, cost_minor=120,
                   transport_metres=0),
            record('rules', 'b', 'failed', wall_ns=20, cpu_ns=9, cost_minor=0),
            record('candidate', 'a', wall_ns=7, cpu_ns=6),
            record('rules', None, wall_ns=3, cost_minor=100),
            record('candidate', None, wall_ns=0)]
    return plan, rows


def run(plan, rows, **kwargs):
    kw = dict(expected_plan_sha256=sha(plan), expected_records_sha256=sha(rows),
              evidence_kind='synthetic_scenario')
    kw.update(kwargs)
    return summarize(plan, rows, **kw)


def test_complete_attempts_missing_distinct_from_zero_and_setup_once():
    plan, rows = fixture()
    r = run(plan, rows)
    rules, cand = r['arms']['rules'], r['arms']['candidate']
    assert rules['planned_attempts'] == cand['planned_attempts'] == 2
    assert rules['statuses']['failed'] == 1
    assert cand['statuses']['missing'] == 1
    assert rules['attempt_metrics']['transport_metres'] == dict(observed=1, missing=1, observed_sum=0, complete_total=None)
    assert rules['attempt_metrics']['cost_minor']['complete_total'] == 120
    assert rules['setup']['cost_minor'] == 100
    assert rules['totals_including_setup']['cost_minor'] == 220
    assert rules['totals_including_setup']['wall_ns'] == 33
    assert cand['totals_including_setup']['wall_ns'] is None
    assert r['clinical_eligible'] is False
    assert r['money'] == plan['money']


def test_no_rows_retains_all_denominators():
    plan, _ = fixture()
    r = run(plan, [])
    assert all(a['statuses']['missing'] == 2 for a in r['arms'].values())
    assert all(a['setup'] is None for a in r['arms'].values())
    assert all(a['totals_including_setup']['wall_ns'] is None for a in r['arms'].values())


@pytest.mark.parametrize('change,match', [({'arm':'other'},'outside'), ({'case':'z'},'outside'),
    ({'status':'unknown'},'status'), ({'extra':1},'fields')])
def test_bad_attempt(change, match):
    p,r=fixture(); r[0].update(change)
    with pytest.raises(ValueError,match=match): run(p,r)


@pytest.mark.parametrize('value', [-1, 1.5, True, 10**19])
def test_bad_quantities(value):
    p,r=fixture(); r[0]['quantities']['cpu_ns']=value
    with pytest.raises(ValueError,match='quantity'): run(p,r)


def test_duplicate_attempt_and_setup():
    p,r=fixture()
    for i in (0,3):
        with pytest.raises(ValueError,match='duplicate'): run(p,r+[r[i]])


def test_exact_pins_and_plan_fields():
    p,r=fixture()
    with pytest.raises(ValueError,match='plan digest'): run(p,r,expected_plan_sha256='b'*64)
    with pytest.raises(ValueError,match='records digest'): run(p,r,expected_records_sha256='b'*64)
    p['cases'].append('a')
    with pytest.raises(ValueError,match='identities'): run(p,r)
    p,r=fixture(); p['money']['price_year']=True
    with pytest.raises(ValueError,match='money'): run(p,r)


def test_observed_compute_cannot_invent_human_resources():
    p,r=fixture()
    with pytest.raises(ValueError,match='compute only'): run(p,r,evidence_kind='observed_compute')
    r=[record('rules','a',wall_ns=3,cpu_ns=2)]
    assert run(p,r,evidence_kind='observed_compute')['evidence_kind']=='observed_compute'
    with pytest.raises(ValueError,match='evidence kind'): run(p,r,evidence_kind='clinical')


def test_closed_quantities_and_missing_setup():
    p,r=fixture(); del r[0]['quantities']['cpu_ns']
    with pytest.raises(ValueError,match='quantity fields'): run(p,r)
    p,r=fixture(); r=[x for x in r if x['case'] is not None]
    assert run(p,r)['arms']['rules']['totals_including_setup']['wall_ns'] is None


def test_measurement_success_failure_and_clock_validation():
    def clocks(values): return iter(values).__next__
    r=measure_compute('rules','a',lambda: 3,wall_clock=clocks([10,20]),cpu_clock=clocks([4,8]))
    assert r==record('rules','a',wall_ns=10,cpu_ns=4)
    def fail(): raise RuntimeError('do not persist this text')
    r=measure_compute('rules','b',fail,wall_clock=clocks([10,30]),cpu_clock=clocks([4,9]))
    assert r==record('rules','b','failed',wall_ns=20,cpu_ns=5)
    assert 'persist' not in repr(r)
    with pytest.raises(ValueError,match='clock'): measure_compute('rules','a',lambda: 3,wall_clock=clocks([10,9]),cpu_clock=clocks([4,8]))


def test_retained_observed_compute_receipt():
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / 'results/benchmarks/b07-resource-use-v0.1.0.json'
    receipt = json.loads(path.read_text())
    plan, report = receipt['plan'], receipt['report']
    assert plan['experiment_sha256'] == sha(receipt['config'])
    assert plan['cases'] == receipt['config']['case_ids']
    assert receipt['unavailable_specialist_records'] == len(plan['cases']) == 54
    records = []
    for case, item in zip(plan['cases'], receipt['template_attempts'], strict=True):
        records.append(record('template', case, item['status'], wall_ns=item['wall_ns'], cpu_ns=item['cpu_ns']))
        records.append(record('unavailable_specialist', case, 'unavailable'))
    assert run(plan, records, evidence_kind='observed_compute',
               expected_plan_sha256=report['plan_sha256'], expected_records_sha256=report['records_sha256']) == report
    assert report['arms']['template']['statuses']['executed'] == 54
    assert report['arms']['unavailable_specialist']['attempt_metrics']['wall_ns']['observed_sum'] is None
    values = sorted(item['wall_ns'] for item in receipt['template_attempts'])
    assert receipt['wall_ns_nearest_rank'] == {'p50': values[26], 'p95': values[51]}


def test_integer_accounting_above_float_precision():
    p, r = fixture()
    r[0]['quantities']['cost_minor'] = 10**17 + 1
    assert run(p, r)['arms']['rules']['totals_including_setup']['cost_minor'] == 10**17 + 101
