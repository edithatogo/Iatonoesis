import pytest

from iatonoesis.readmission_subgroups import audit_panel, run_subgroups


def fixture():
    labels = [0, 1] * 24
    groups = [f'g{i}' for i in range(48)]
    strata = ['a'] * 24 + ['b'] * 24
    scores = {'base': [.5]*48, 'challenger': [.25, .75]*24}
    return labels, groups, strata, scores


def test_releases_whole_panel_only_with_sufficient_patient_and_class_support():
    y, g, strata, scores = fixture()
    out = audit_panel(y, g, strata, scores, categories=('a', 'b'), draws=40)
    assert out['status'] == 'released_synthetic_only'
    a = out['strata']['a']
    assert a['groups'] == 24 and a['encounters'] == 24
    assert a['models']['challenger']['brier'] == .0625
    assert a['models']['challenger']['calibration_gap'] == 0
    assert a['comparisons']['challenger_minus_base']['brier']['difference'] == -.1875
    assert 'bins' not in a['models']['challenger']


def test_sparse_stratum_withholds_entire_panel_without_counts():
    y, g, strata, scores = fixture()
    strata[-1] = 'c'
    result = audit_panel(y, g, strata, scores, categories=('a', 'b', 'c'), draws=40)
    assert result == {'status': 'withheld_insufficient_group_or_class_support'}
    # No subgroup counts, complementary cells, or metrics even for large strata.
    assert 'strata' not in result
    # Many encounters for a single patient cannot substitute for independent groups.
    assert audit_panel(y, ['same']*48, ['a']*48, scores, categories=('a',), draws=40) == result


def test_validation_precedes_suppression():
    y, g, strata, scores = fixture()
    with pytest.raises(ValueError):
        audit_panel(y, g, strata, scores, categories=('a',), draws=40)
    with pytest.raises(ValueError):
        audit_panel(y, g, strata, {'base': [.5], 'challenger': [.5]*48}, categories=('a','b'), draws=40)
    with pytest.raises(ValueError):
        audit_panel(y, g, strata, scores, categories=('a','a','b'), draws=40)
    with pytest.raises(ValueError):
        audit_panel(y, g, strata, {'base': [.5]*48, 'challenger': [1.1]*48}, categories=('a','b'), draws=40)


def test_synthetic_scope_and_prespecified_panels():
    result = run_subgroups()
    assert result['scope'] == 'synthetic_engineering_only'
    assert result['clinical_fit'] is False
    assert result['min_class_groups'] == result['min_groups'] == 10
    assert set(result['panels']) == {'age_band','a1c_measurement'}
    assert result['panels']['age_band']['status'] == 'withheld_insufficient_group_or_class_support'
    assert result['panels']['a1c_measurement']['status'] == 'withheld_insufficient_group_or_class_support'
