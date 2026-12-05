import pytest

from iatonoesis import readmission_tabicl as module


def fixture():
    row = dict(age='[40-50)', admission_type_id='1', admission_source_id='1',
               number_outpatient='0', number_emergency='0', number_inpatient='2',
               time_in_hospital='4', num_lab_procedures='30', num_procedures='1',
               num_medications='10', max_glu_serum='None', A1Cresult='None',
               insulin='Steady', metformin='No', change='No', diabetesMed='Yes')
    return {'development': [('a', row, 0), ('b', dict(row, number_inpatient='3'), 1)],
            'calibration': [('c', dict(row, age='[90-100)'), 1)],
            'test': [('d', dict(row, number_inpatient='?'), 0)]}


def test_dense_views_development_only_and_explicit_missingness():
    keys, data = module.dense_views(fixture(), admission_only=True)
    assert 'age=[90-100)' not in keys
    assert data['calibration'][0][keys.index('age=__UNSEEN__')] == 1
    assert data['test'][0][keys.index('number_inpatient:missing')] == 1
    assert len({len(row) for rows in data.values() for row in rows}) == 1
    assert 'time_in_hospital' not in keys
    assert not any('patient_nbr' in k or 'readmitted' in k for k in keys)
    keys, data = module.dense_views(fixture(), admission_only=False)
    assert data['test'][0][keys.index('A1Cresult=__NOT_MEASURED__')] == 1


def test_probability_validation_and_float32_rounding():
    class Model:
        classes_ = [0, 1]
        def predict_proba(self, rows):
            return [[.29999998, .7] for _ in rows]
    assert module.checked_probabilities(Model(), [[0]]) == [.7]
    Model.classes_ = [1, 0]
    with pytest.raises(ValueError, match='class order'):
        module.checked_probabilities(Model(), [[0]])
    Model.classes_ = [0, 1]
    Model.predict_proba = lambda self, rows: [[.2, .3]]
    with pytest.raises(ValueError, match='probabilities'):
        module.checked_probabilities(Model(), [[0]])


def test_checkpoint_mismatch_prevents_loading(tmp_path, monkeypatch):
    path = tmp_path / 'bad.ckpt'
    path.write_bytes(b'bad')
    def unexpected():
        pytest.fail('runtime must not load unverified checkpoint')
    monkeypatch.setattr(module, 'load_runtime', unexpected)
    result = module.run_tabicl(path)
    assert result['status'] == 'unavailable_checkpoint'
    assert 'arms' not in result and result['clinical_fit'] is False


def test_runtime_version_and_cpu_gate(monkeypatch):
    monkeypatch.setattr(module, 'version', lambda _: '0.0.0')
    with pytest.raises(ValueError, match='runtime pin'):
        module.load_runtime()


def test_missing_runtime_retains_explicit_failure(tmp_path, monkeypatch):
    from importlib.metadata import PackageNotFoundError
    monkeypatch.setattr(module, 'verify_bytes', lambda *args: {'bytes': module.SIZE, 'sha256': module.SHA256})
    def unavailable():
        raise PackageNotFoundError('tabicl')
    monkeypatch.setattr(module, 'load_runtime', unavailable)
    result = module.run_tabicl(tmp_path / 'placeholder')
    assert result['status'] == 'unavailable_runtime' and 'arms' not in result


def test_successful_adapter_only_fits_development_and_pairs_test(tmp_path, monkeypatch):
    parts = fixture()
    seen = []
    class Classifier:
        classes_ = [0, 1]
        def __init__(self, **kwargs):
            assert kwargs['device'] == 'cpu' and kwargs['allow_auto_download'] is False
            assert kwargs['n_jobs'] == 1 and kwargs['model_path'] == tmp_path / 'checkpoint'
        def fit(self, rows, labels):
            assert labels == [0, 1] and len(rows) == 2
            seen.append(len(rows[0]))
            return self
        def predict_proba(self, rows):
            assert len(rows) == 1
            return [[.7, .3]]
    groups = {p: {x[0] for x in rows} for p, rows in parts.items()}
    monkeypatch.setattr(module, 'verify_bytes', lambda *args: {'bytes': module.SIZE, 'sha256': module.SHA256})
    monkeypatch.setattr(module, 'load_runtime', lambda: (Classifier, list))
    monkeypatch.setattr(module, 'synthetic_partitions', lambda: (parts, groups, 0))
    monkeypatch.setattr(module, 'synthetic_scores', lambda _: {'test': {'admission_logistic': [.4], 'discharge_logistic': [.4]}})
    monkeypatch.setattr(module, 'metrics', lambda y, p: {'n': len(y), 'brier': sum((a-b)**2 for a,b in zip(y,p))/len(y)})
    def paired(y, groups, scores, contrasts):
        assert y == [0] and groups == ['d']
        assert len(contrasts) == 3 and scores['discharge_tabicl'] == [.3]
        return {'groups': len(groups)}
    monkeypatch.setattr(module, 'paired_cluster_intervals', paired)
    result = module.run_tabicl(tmp_path / 'checkpoint')
    assert result['status'] == 'synthetic_runtime_executed'
    assert result['arms']['admission_tabicl']['brier'] == pytest.approx(.09)
    assert result['bootstrap'] == {'groups': 1}
    assert result['patient_group_overlap'] == 0
    assert seen[0] < seen[1]
    assert 'predictions' not in result and 'patient_ids' not in result


def test_runtime_load_only_pinned_cpu(monkeypatch):
    import sys
    from types import SimpleNamespace
    calls = []
    classifier = object()
    array = object()
    monkeypatch.setattr(module, 'version', lambda name: {'tabicl': module.VERSION, 'torch': module.TORCH_VERSION}[name])
    monkeypatch.setitem(sys.modules, 'torch', SimpleNamespace(
        set_num_threads=lambda x: calls.append(('threads', x)),
        manual_seed=lambda x: calls.append(('seed', x)),
        use_deterministic_algorithms=lambda x: calls.append(('deterministic', x))))
    monkeypatch.setitem(sys.modules, 'numpy', SimpleNamespace(asarray=array,
        random=SimpleNamespace(seed=lambda x: calls.append(('numpy_seed', x)))))
    monkeypatch.setitem(sys.modules, 'tabicl', SimpleNamespace(TabICLClassifier=classifier))
    assert module.load_runtime() == (classifier, array)
    assert calls == [('numpy_seed', module.SEED), ('threads', 1), ('seed', module.SEED), ('deterministic', True)]


def test_cli_retains_failure_and_success(tmp_path, monkeypatch):
    import json
    import sys
    path, output = tmp_path / 'weights', tmp_path / 'receipt.json'
    monkeypatch.setattr(sys, 'argv', ['readmission_tabicl', '--checkpoint', str(path), '--output', str(output)])
    monkeypatch.setattr(module, 'run_tabicl', lambda p: {'status': 'unavailable_checkpoint'})
    with pytest.raises(SystemExit) as exc:
        module.main()
    assert exc.value.code == 1
    assert json.loads(output.read_text()) == {'status': 'unavailable_checkpoint'}
    monkeypatch.setattr(module, 'run_tabicl', lambda p: {'status': 'synthetic_runtime_executed'})
    module.main()
    assert json.loads(output.read_text()) == {'status': 'synthetic_runtime_executed'}


def test_repeatability_accepts_only_bounded_float_differences():
    first = {'status': 'synthetic_runtime_executed', 'n': 69, 'arms': {'m': [0.25, None, 1]}}
    second = {'status': 'synthetic_runtime_executed', 'n': 69, 'arms': {'m': [0.25000008, None, 1]}}
    report = module.compare_receipts(first, second)
    assert report['status'] == 'passed' and not report['exact_values']
    assert report['float_differences'] == 1
    assert report['max_absolute_difference'] == pytest.approx(8e-8)
    assert report['absolute_tolerance'] == 2**-20
    assert module.compare_receipts(first, first)['exact_values']
    for changed in ({**second, 'n': 70}, {**second, 'n': 69.0},
                    {**second, 'arms': {'m': [0.251, None, 1]}},
                    {**second, 'arms': {'m': [float('nan'), None, 1]}},
                    {**second, 'arms': {'m': [0.25, None]}},
                    {**second, 'arms': {'other': [0.25, None, 1]}},
                    {**second, 'status': 'unavailable_runtime'}):
        assert module.compare_receipts(first, changed)['status'] == 'failed'
