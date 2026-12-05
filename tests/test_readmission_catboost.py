import pytest

from iatonoesis import readmission_catboost as module
from iatonoesis.readmission_baseline import synthetic_partitions
from iatonoesis.readmission_cohort import ADMISSION_FEATURES, DISCHARGE_FEATURES


def test_native_views_share_rows_and_preserve_types():
    parts, _, _ = synthetic_partitions()
    fields, cats, data = module.prepare_views(parts, admission_only=False)
    assert fields == DISCHARGE_FEATURES
    assert 'readmitted' not in fields and 'patient_nbr' not in fields
    assert fields.index('A1Cresult') in cats
    assert fields.index('number_inpatient') not in cats
    assert set(data) == {'development', 'calibration', 'test'}
    assert len(data['test']) == len(parts['test'])
    assert all(isinstance(row[fields.index('number_inpatient')], float) for row in data['test'])
    assert {row[fields.index('A1Cresult')] for row in data['test']} <= {'>8', '__NOT_MEASURED__'}
    assert module.prepare_views(parts, admission_only=True)[0] == ADMISSION_FEATURES


def test_paired_adapter_uses_development_only(monkeypatch):
    class Classifier:
        def __init__(self, **kwargs):
            assert kwargs['task_type'] == 'CPU' and kwargs['thread_count'] == 1
            assert kwargs['allow_writing_files'] is False
            self.classes_ = [0, 1]

        def fit(self, rows, labels, *, cat_features):
            assert len(rows) == len(labels) == 155
            assert cat_features
            return self

        def predict_proba(self, rows):
            return [[.75, .25] for _ in rows]

    monkeypatch.setattr(module, 'load_runtime', lambda: Classifier)
    r = module.run_catboost()
    assert r['scope'] == 'synthetic_engineering_only' and not r['clinical_fit']
    assert r['status'] == 'synthetic_runtime_executed'
    assert r['patient_group_overlap'] == 0
    assert set(r['arms']) == {'prevalence','admission_logistic','discharge_logistic','admission_catboost','discharge_catboost'}
    assert all(x['n'] == 69 for x in r['arms'].values())
    assert r['arms']['admission_catboost']['auroc'] == .5
    assert 'predictions' not in r
    assert r['bootstrap']['groups'] == 55
    assert 'admission_catboost_minus_admission_logistic' in r['bootstrap']['comparisons']


def test_unavailable_and_version_mismatch_fail_closed(monkeypatch):
    from importlib.metadata import PackageNotFoundError
    def missing(_):
        raise PackageNotFoundError('catboost')
    monkeypatch.setattr(module, 'version', missing)
    assert module.run_catboost()['status'] == 'unavailable_runtime'
    monkeypatch.setattr(module, 'version', lambda _: '0.0.0')
    assert module.run_catboost()['status'] == 'unavailable_runtime'


def test_reversed_class_order_rejected():
    class Bad:
        classes_ = [1, 0]
        def predict_proba(self, rows):
            return [[.5,.5] for _ in rows]
    with pytest.raises(ValueError, match='class order'):
        module.checked_scores(Bad(), [[0]])


def test_malformed_probability_output_rejected():
    class Bad:
        classes_ = [0,1]
        def predict_proba(self, rows):
            return [[.1, .2] for _ in rows]
    with pytest.raises(ValueError, match='probabilities'):
        module.checked_scores(Bad(), [[0]])


def test_runtime_pin_import(monkeypatch):
    import sys
    from types import SimpleNamespace
    sentinel = object()
    monkeypatch.setattr(module, 'version', lambda _: module.VERSION)
    monkeypatch.setitem(sys.modules, 'catboost', SimpleNamespace(CatBoostClassifier=sentinel))
    assert module.load_runtime() is sentinel


def test_native_numeric_missingness():
    import math
    parts, _, _ = synthetic_partitions()
    parts['development'][0][1]['number_inpatient'] = '?'
    fields, _, data = module.prepare_views(parts, admission_only=True)
    assert math.isnan(data['development'][0][fields.index('number_inpatient')])
