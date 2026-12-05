import pytest

from iatonoesis.readmission_assurance import (
    apply_recalibration, fit_calibration, paired_cluster_intervals, run_assurance,
)
from iatonoesis.readmission_baseline import run_synthetic


def test_well_calibrated_scores_and_degenerate_cases():
    y = [0, 0, 0, 1, 0, 1, 1, 1]
    p = [.25]*4 + [.75]*4
    fitted = fit_calibration(y, p)
    assert fitted['status'] == 'fitted'
    assert fitted['intercept'] == pytest.approx(0, abs=1e-9)
    assert fitted['slope'] == pytest.approx(1, abs=1e-9)
    assert fitted['offset_intercept'] == pytest.approx(0, abs=1e-9)
    assert apply_recalibration(fitted, p) == pytest.approx(p)
    constant = fit_calibration(y, [.2]*8)
    assert constant['status'] == 'constant_scores' and constant['slope'] is None
    assert apply_recalibration(constant, [.2]*3) == pytest.approx([.5]*3)
    for labels, scores in [([1, 1], [.1, .9]), ([0, 1], [0., 1.]), ([0, 1], [.9, .1])]:
        unavailable = fit_calibration(labels, scores)
        assert unavailable['status'].startswith('unavailable_')
        with pytest.raises(ValueError):
            apply_recalibration(unavailable, scores)
    with pytest.raises(ValueError):
        fit_calibration([0, 1], [-.1, .5])


def test_paired_cluster_resampling_is_encounter_weighted():
    y, groups = [0, 0, 1], ['a', 'a', 'b']
    scores = {'base': [0., 0., 1.], 'worse': [1., 1., 1.]}
    result = paired_cluster_intervals(y, groups, scores, [('base', 'worse')], draws=100)
    assert result == paired_cluster_intervals(y, groups, scores, [('base', 'worse')], draws=100)
    assert result['groups'] == 2 and result['encounters'] == 3
    brier = result['comparisons']['worse_minus_base']['brier']
    assert brier['difference'] == pytest.approx(2/3)
    assert brier['lower'] == 0 and brier['upper'] == 1 and brier['valid_draws'] == 100
    auc = result['comparisons']['worse_minus_base']['auroc']
    assert auc['valid_draws'] < 95 and auc['lower'] is None
    with pytest.raises(ValueError):
        paired_cluster_intervals(y, ['a']*3, scores, [('base', 'worse')], draws=100)


def test_assurance_preserves_prior_raw_scores_and_recalibration_is_separate():
    result = run_assurance()
    assert result['scope'] == 'synthetic_engineering_only' and result['clinical_fit'] is False
    assert result['raw_metrics'] == run_synthetic()['arms']
    assert result['calibration_rows'] == run_synthetic()['partitions']['calibration']['rows']
    assert result['bootstrap']['groups'] == run_synthetic()['partitions']['test']['groups']
    assert set(result['calibration_fit']) == set(result['raw_metrics'])
    assert all(x['n'] == result['bootstrap']['encounters'] for x in result['recalibrated_metrics'].values())
    assert 'predictions' not in result and 'patient_ids' not in result


def test_bootstrap_rejects_mismatched_score_lengths_before_metrics(monkeypatch):
    from iatonoesis import readmission_assurance

    def unexpected(*args):
        raise AssertionError('metric calculation must not start with mismatched inputs')

    monkeypatch.setattr(readmission_assurance, '_measures', unexpected)
    with pytest.raises(ValueError, match='invalid paired bootstrap inputs'):
        paired_cluster_intervals([0, 1], ['a', 'b'], {'base': [.2, .8], 'bad': [.4]},
                                 [('base', 'bad')], draws=100)
