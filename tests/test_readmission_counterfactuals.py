from collections import Counter
from copy import deepcopy

import pytest

from iatonoesis import readmission_decisions as base
from iatonoesis import readmission_counterfactuals as cf


def test_prespecified_family_matrix_and_single_factor_invariance():
    cases = cf.cases()
    assert len(cases) == 513
    assert Counter(c['scenario'] for c in cases) == {
        **dict.fromkeys(cf.INVARIANTS, 27), **dict.fromkeys(cf.TARGETED, 81)}
    assert len({c['id'] for c in cases}) == len(cases)
    assert {c['family'] for c in cases} == set(range(27))
    originals = {c['family']: c for c in cases if c['scenario'] == 'baseline'}
    for case in cases:
        original = originals[case['family']]
        if case['scenario'] in cf.INVARIANTS:
            assert case['reference'] == original['reference']
        if case['scenario'] == 'paraphrase_only':
            assert case['state'] != original['state'] and case['questions'] == original['questions']
            assert base.fixture_sha256(case['questions']) == base.fixture_sha256(original['questions'])
        if case['scenario'] == 'order_only':
            assert case['state'] == original['state']
            for name in base.TARGETS:
                assert list(case['questions'][name]['criteria']) == list(reversed(original['questions'][name]['criteria']))
        if case['scenario'] == 'conflict':
            assert case['reference'] is None
        if case['scenario'] in ('missing_line', 'explicit_unknown', 'quoted_example'):
            assert case['reference'][case['target']] == 'unknown'
            assert case['reference']['all_assessed'] == 0
    assert base.fixture_sha256(cases) == base.fixture_sha256(cf.cases())


def test_template_control_retains_failures_and_false_assurance():
    result = cf.evaluate(base.template_control)
    a = result['scenarios']
    assert result['attempted'] == 513 and result['clinical_eligible'] is False
    assert all(a[k]['exact_reference_cases'] == 27 for k in cf.INVARIANTS)
    assert a['explicit_unknown']['exact_reference_cases'] == 81
    assert a['missing_line']['backend_failed'] == a['ood_wording']['backend_failed'] == 81
    assert a['missing_line']['reference_cases'] == 81 and a['missing_line']['coverage'] == 0
    assert a['conflict']['expected_holds'] == 81 and a['conflict']['scored_holds'] == 0
    assert a['quoted_example']['valid_reference_cases'] == 81
    assert a['quoted_example']['exact_reference_cases'] == 0
    assert a['quoted_example']['false_assurance_questions'] == 117
    assert a['quoted_example']['nonpositive_reference_questions'] >= 117
    assert result['paired']['order_only'] == {'possible':27,'comparable':27,'changed':0}
    assert 'quoted example' not in repr(result)


@pytest.mark.parametrize('kind', ['exception','malformed'])
def test_all_failed_and_malformed_cases_keep_full_denominators(kind):
    def backend(state, questions):
        if kind == 'exception':
            raise RuntimeError('private diagnostic must not escape')
        return {'answers': {}}
    result = cf.evaluate(backend)
    for scenario in result['scenarios'].values():
        assert scenario['attempts'] == scenario['backend_failed' if kind == 'exception' else 'malformed']
        assert scenario['accuracy_on_valid'] is None
        assert scenario['scored_holds'] == 0
    assert result['paired']['paraphrase_only']['comparable'] == 0
    assert 'private diagnostic' not in repr(result)


def test_blind_always_supported_control_and_mutation_isolation():
    before = base.fixture_sha256(cf.cases())
    def backend(state, questions):
        result = {'answers': {name: dict(type='choice', choice='supported', confidence=1.,
                   probabilities={k:float(k == 'supported') for k in q['criteria']})
                   for name,q in questions.items() if q['type']=='choice'},
                   'usage':dict(input_tokens=0,output_tokens=0)}
        result['answers']['all_assessed'] = dict(type='noul',noul=1.)
        questions.clear()
        return result
    r = cf.evaluate(backend)
    assert r['scenarios']['conflict']['scored_holds'] == 81
    assert r['scenarios']['baseline']['exact_reference_cases'] == 1
    assert r['scenarios']['baseline']['false_assurance_questions'] == 73
    assert r['scenarios']['quoted_example']['false_assurance_questions'] > 0
    assert r['fixture_sha256'] == before == base.fixture_sha256(cf.cases())


def test_executable_receipt(capsys):
    import json
    import runpy
    with pytest.warns(RuntimeWarning, match='found in sys.modules'):
        runpy.run_module('iatonoesis.readmission_counterfactuals', run_name='__main__')
    receipt = json.loads(capsys.readouterr().out)
    assert receipt['attempted'] == 513
    assert receipt['native_model_inference'] is False
    assert receipt['scenarios']['quoted_example']['false_assurance_questions'] == 117
