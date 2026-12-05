import math

import pytest

from iatonoesis import readmission_decisions as module


def test_factorial_fixture_and_paired_renderings():
    cases = module.generated_cases()
    assert len(cases) == 54 and len({c['family'] for c in cases}) == 27
    for first, second in zip(cases[::2], cases[1::2], strict=True):
        assert first['reference'] == second['reference']
        assert first['state'] != second['state']
        assert list(first['questions']['medication']['criteria']) == list(reversed(second['questions']['medication']['criteria']))
    assert module.fixture_sha256(cases) == module.fixture_sha256(module.generated_cases())


def test_native_response_validation_rejects_invalid_outputs():
    case = module.generated_cases()[0]
    good = module.template_control(case['state'], case['questions'])
    parsed = module.parse_response(case['questions'], good)
    assert parsed['medication']['label'] == 'supported'
    assert parsed['all_assessed']['label'] == 1
    for bad in (
        {**good, 'answers': {}},
        {**good, 'usage': {'input_tokens': 4, 'output_tokens': 1}},
        {**good, 'usage': {'input_tokens': True, 'output_tokens': 0}},
        {**good, 'answers': dict(good['answers'], medication={'type': 'choice', 'choice': 'supported', 'probabilities': {'supported': .8, 'contradicted': .4, 'unknown': .1}, 'confidence': .8})},
        {**good, 'answers': dict(good['answers'], all_assessed={'type': 'noul', 'noul': math.nan})},
        {**good, 'answers': dict(good['answers'], medication={'type': 'choice', 'choice': 'supported', 'probabilities': {'supported': 1., 'contradicted': 0., 'unknown': 0.}, 'confidence': .5})},
    ):
        with pytest.raises(ValueError):
            module.parse_response(case['questions'], bad)


def test_template_control_is_perfect_but_not_model_evidence():
    result = module.evaluate(module.template_control)
    assert result['status'] == 'complete' and result['clinical_fit'] is False
    assert result['cases'] == 54 and result['families'] == 27
    assert result['paired_renderings']['comparable'] == 108
    assert result['paired_renderings']['label_disagreements'] == 0
    assert set(result['questions']) == {'medication', 'followup', 'monitoring', 'all_assessed'}
    for q in result['questions'].values():
        assert q['available'] == 54 and q['accuracy_on_available'] == 1 and q['brier'] == 0
        assert q['unsupported_assurance'] == 0
    assert 'predictions' not in result and 'cases_data' not in result


def test_failure_is_not_unknown_or_correct():
    def unavailable(state, questions):
        raise RuntimeError('test failure')
    result = module.evaluate(unavailable)
    assert result['status'] == 'incomplete'
    assert result['unavailable_cases'] == 54
    assert all(q['available'] == 0 and q['accuracy_on_available'] is None and q['brier'] is None for q in result['questions'].values())
    assert result['paired_renderings']['comparable'] == 0


def test_false_assurance_and_rendering_sensitivity():
    def always_positive(state, questions):
        answer = module.template_control(state, questions)
        for name in ('medication', 'followup', 'monitoring'):
            answer['answers'][name] = {'type': 'choice', 'choice': 'supported', 'confidence': 1., 'probabilities': {'supported': 1., 'contradicted': 0., 'unknown': 0.}}
        return answer
    result = module.evaluate(always_positive)
    assert result['questions']['medication']['unsupported_assurance'] == 36
    assert result['questions']['medication']['accuracy_on_available'] == pytest.approx(1/3)
    assert result['questions']['medication']['brier'] == pytest.approx(4/3)

    def order_sensitive(state, questions):
        answer = module.template_control(state, questions)
        name = 'medication'
        pick = next(iter(questions[name]['criteria']))
        answer['answers'][name] = {'type': 'choice', 'choice': pick, 'confidence': 1., 'probabilities': {k: float(k == pick) for k in questions[name]['criteria']}}
        return answer
    assert module.evaluate(order_sensitive)['paired_renderings']['label_disagreements'] == 27
