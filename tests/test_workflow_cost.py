import pytest

from iatonoesis.workflow_cost import compare, sensitivity
from iatonoesis.run_contracts import canonical_sha256


def params(**changes):
    p = dict(cases=100, hard_holds=20, candidates=40, manual_seconds=300,
             review_seconds=120, administrator_seconds=60, extra_administrator_seconds=30,
             clinician_minor_per_second=3, administrator_minor_per_second=1,
             compute_minor_per_attempt=10, setup_minor=1000)
    p.update(changes)
    return p


def run(**changes):
    p = params(**changes)
    return compare(p, expected_sha256=canonical_sha256(p))


def test_paired_workload_and_cost_arithmetic():
    r = run()
    assert r['assisted_workflow'] == dict(planned=100, manual_reviews=60, candidate_reviews=40,
        hard_holds=20, assumed_model_attempts=80, residual_fallbacks=40)
    assert r['conventional']['clinician_seconds'] == 30000
    assert r['assisted']['clinician_seconds'] == 22800
    assert r['incremental']['clinician_seconds'] == -7200
    assert r['incremental']['administrator_seconds'] == 2400
    assert r['assisted']['verification_seconds'] == 4800
    assert r['incremental']['cost_minor'] == -17400
    assert r['break_even_candidates'] == 8
    assert r['clinical_eligible'] is False
    assert r['clinical_outcomes'] is None
    assert r['incremental']['wall_ns'] is None
    assert r['incremental']['transport_seconds'] is None
    assert r == run()


def test_zero_candidates_still_costs_fallback_and_overhead():
    r = run(candidates=0)
    assert r['assisted_workflow']['manual_reviews'] == 100
    assert r['incremental']['clinician_seconds'] == 0
    assert r['incremental']['cost_minor'] == 4200


def test_review_slower_than_conventional_no_break_even():
    r = run(review_seconds=360)
    assert r['incremental']['clinician_seconds'] == 2400
    assert r['incremental']['cost_minor'] > 0
    assert r['break_even_candidates'] is None


def test_all_held_no_model_attempts():
    r = run(hard_holds=100, candidates=0)
    assert r['assisted_workflow']['assumed_model_attempts'] == 0
    assert r['incremental']['cost_minor'] == 1000
    assert r['break_even_candidates'] is None


def test_no_overhead_zero_gain_boundary():
    r = run(review_seconds=300, extra_administrator_seconds=0,
            compute_minor_per_attempt=0, setup_minor=0)
    assert r['incremental']['cost_minor'] == 0
    assert r['break_even_candidates'] == 0


def test_break_even_infeasible_and_exact_boundary():
    assert run(setup_minor=100000)['break_even_candidates'] is None
    r = run(candidates=10, extra_administrator_seconds=0, compute_minor_per_attempt=0,
            setup_minor=5400)
    assert r['break_even_candidates'] == 10 and r['incremental']['cost_minor'] == 0


@pytest.mark.parametrize('changes', [dict(cases=0),dict(cases=2001),dict(hard_holds=101),
    dict(candidates=81),dict(candidates=True),dict(manual_seconds=-1),dict(review_seconds=1.2),
    dict(setup_minor=10**13),dict(unexpected=1)])
def test_invalid_scenarios(changes):
    with pytest.raises(ValueError): run(**changes)


def test_independent_scenario_pin():
    with pytest.raises(ValueError, match='digest'):
        compare(params(), expected_sha256='a'*64)


def test_sensitivity_grid_complete_and_labelled():
    r = sensitivity()
    assert r['scope'] == 'synthetic_cost_consequence_sensitivity'
    assert len(r['scenarios']) == 45
    assert len({s['scenario_sha256'] for s in r['scenarios']}) == 45
    assert all(s['clinical_outcomes'] is None for s in r['scenarios'])
    values = [s['incremental']['cost_minor'] for s in r['scenarios']]
    assert r['incremental_cost_minor_range'] == [min(values),max(values)]
    assert min(values) < 0 < max(values)
    assert r == sensitivity()


def test_cli_receipt_reproduces_grid_digest(capsys):
    import json
    import runpy
    with pytest.warns(RuntimeWarning, match='found in sys.modules'):
        runpy.run_module('iatonoesis.workflow_cost', run_name='__main__')
    assert json.loads(capsys.readouterr().out) == sensitivity()
