import pytest

from iatonoesis.readmission_baseline import encode, fit_encoder, fit_logistic, probability, metrics, run_synthetic


def test_development_encoder_and_unknown():
    train = [{'age': '[40-50)', 'number_inpatient': '0'}, {'age': '[50-60)', 'number_inpatient': '3'}]
    enc = fit_encoder(train)
    x = encode(enc, {'age': '[90-100)', 'number_inpatient': '__UNKNOWN__'})
    assert x['age=__UNSEEN__'] == 1 and x['number_inpatient:missing'] == 1
    assert 'age=[90-100)' not in x
    assert encode(enc, train[0])['number_inpatient'] < encode(enc, train[1])['number_inpatient']
    with pytest.raises(ValueError):
        encode(enc, {'age': '[40-50)', 'number_inpatient': '-1'})
    with pytest.raises(ValueError):
        encode(enc, {'age': '[40-50)', 'number_inpatient': '1', 'readmitted': 'NO'})


def test_logistic_learns_direction_and_rejects_invalid_labels():
    rows = [{'x': -1.0}, {'x': -1.0}, {'x': 1.0}, {'x': 1.0}]
    w = fit_logistic(rows, [0, 0, 1, 1])
    assert probability(w, rows[0]) < .5 < probability(w, rows[-1])
    with pytest.raises(ValueError):
        fit_logistic(rows, [0, 0, 1, 2])
    with pytest.raises(ValueError):
        fit_logistic(rows, [0, 0, 0, 0])


def test_metrics_ties_and_decision_curve():
    perfect = metrics([0, 1], [.1, .9])
    assert perfect['auroc'] == 1 and perfect['average_precision'] == 1
    tied = metrics([0, 1], [.5, .5])
    assert tied['auroc'] == tied['average_precision'] == .5
    assert tied['brier'] == .25 and tied['decision_curve'][0]['none'] == 0
    assert metrics([0, 0], [.1, .2])['auroc'] is None
    with pytest.raises(ValueError):
        metrics([0, 1], [-.1, .9])


def test_synthetic_receipt_is_paired_and_reproducible():
    r = run_synthetic()
    assert r == run_synthetic()
    assert r['scope'] == 'synthetic_engineering_only' and r['clinical_fit'] is False
    assert r['patient_group_overlap'] == 0
    assert set(r['arms']) == {'prevalence', 'admission_logistic', 'discharge_logistic'}
    assert len({a['n'] for a in r['arms'].values()}) == 1
    assert r['arms']['prevalence']['n'] == r['partitions']['test']['rows']
    assert r['arms']['prevalence']['auroc'] == .5
    assert 'predictions' not in r and 'patient_ids' not in r


def test_synthetic_empty_partition_rejected(monkeypatch):
    from iatonoesis import readmission_baseline
    monkeypatch.setattr(readmission_baseline, 'group_partition', lambda _: 'test')
    with pytest.raises(ValueError, match='empty synthetic partition'):
        run_synthetic()


def test_average_precision_reversed_and_mixed_ties():
    assert metrics([1, 0], [.1, .9])['average_precision'] == .5
    assert metrics([1, 0, 1], [.9, .9, .1])['average_precision'] == pytest.approx((.5 + 2/3)/2)
