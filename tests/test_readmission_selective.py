import pytest

from iatonoesis.readmission_selective import (
    confidence_curve, evaluate_sets, fit_group_conformal, prediction_set, run_selective,
)


def test_calibration_uses_one_maximum_per_patient():
    fit = fit_group_conformal([0]*5, [.9, .9, .9, .1, .2], ['a', 'a', 'a', 'b', 'c'], alpha=.5)
    assert fit['groups'] == 3 and fit['encounters'] == 5
    assert fit['rank'] == 2 and fit['threshold'] == .2
    trivial = fit_group_conformal([0], [.2], ['a'], alpha=.1)
    assert trivial['threshold'] == 1 and trivial['status'] == 'trivial_all_labels'
    with pytest.raises(ValueError):
        fit_group_conformal([0, 1], [.2, .8], ['a'], alpha=.1)


def test_sets_and_groupwise_coverage():
    assert prediction_set(.2, .4) == (0,)
    assert prediction_set(.8, .4) == (1,)
    assert prediction_set(.5, .4) == ()
    assert prediction_set(.5, .7) == (0, 1)
    r = evaluate_sets([0, 1, 1, 0], [.2, .2, .8, .5], ['a', 'a', 'b', 'c'], .4)
    assert r['encounter_coverage'] == .5
    assert r['group_simultaneous_coverage'] == pytest.approx(1/3)
    assert r['singleton_count'] == 3 and r['empty_count'] == 1
    assert r['singleton_error_rate'] == pytest.approx(1/3)
    r = evaluate_sets([0, 1], [.5, .5], ['a', 'b'], .7)
    assert r['both_count'] == 2 and r['singleton_error_rate'] is None
    with pytest.raises(ValueError):
        prediction_set(1.1, .4)


def test_fixed_confidence_thresholds_and_no_coverage():
    r = confidence_curve([0, 1, 1], [.1, .6, .4])
    assert r[0]['coverage'] == 1 and r[0]['selective_error_rate'] == pytest.approx(1/3)
    assert r[-1]['coverage'] == 0 and r[-1]['selective_error_rate'] is None


def test_synthetic_only_no_recalibration_label_reuse():
    r = run_selective()
    assert r['scope'] == 'synthetic_engineering_only' and not r['clinical_fit']
    assert r['score_origin'] == 'development_only_raw'
    assert set(r['arms']) == {'prevalence', 'admission_logistic', 'discharge_logistic'}
    assert r['calibration_groups'] == 58 and r['test_groups'] == 55
    assert 'predictions' not in r and 'patient_ids' not in r
    for arm in r['arms'].values():
        assert len(arm['conformal']) == 3
        for c in arm['conformal']:
            assert c['fit']['groups'] == 58 and c['test']['groups'] == 55
