import pytest

from iatonoesis import readmission_tabpfn as module


def fixture():
    row = dict(age='[40-50)', admission_type_id='1', admission_source_id='1',
               number_outpatient='0', number_emergency='0', number_inpatient='2',
               time_in_hospital='4', num_lab_procedures='30', num_procedures='1',
               num_medications='10', max_glu_serum='None', A1Cresult='None',
               insulin='Steady', metformin='No', change='No', diabetesMed='Yes')
    return {'development': [('a', row, 0), ('b', dict(row, number_inpatient='3'), 1)],
            'calibration': [('c', dict(row, age='[90-100)'), 1)],
            'test': [('d', dict(row, number_inpatient='?'), 0)]}


def test_checkpoint_gate_precedes_runtime(tmp_path, monkeypatch):
    path = tmp_path / module.CHECKPOINT
    path.write_bytes(b'wrong bytes')
    def unexpected():
        pytest.fail('must not load unverified checkpoint')
    monkeypatch.setattr(module, 'load_runtime', unexpected)
    assert module.run_tabpfn(path)['status'] == 'unavailable_checkpoint'
    assert module.run_tabpfn(tmp_path / 'tabpfn-v3.5.ckpt')['status'] == 'unavailable_checkpoint'


def test_runtime_pin(monkeypatch):
    monkeypatch.setattr(module, 'version', lambda _: '0.0.0')
    with pytest.raises(ValueError, match='runtime pin'):
        module.load_runtime()


def test_runtime_safety_and_cpu_settings(monkeypatch):
    import os
    import sys
    from types import SimpleNamespace
    calls = []
    classifier = object()
    array = object()
    scan = object()
    monkeypatch.setattr(module, 'version', lambda name: {'tabpfn': module.VERSION, 'torch': module.TORCH_VERSION}[name])
    for key in ('TORCH_FORCE_WEIGHTS_ONLY_LOAD', 'TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD', 'HF_HUB_OFFLINE', 'HF_HUB_DISABLE_TELEMETRY', 'DO_NOT_TRACK'):
        monkeypatch.setenv(key, '0')
    monkeypatch.setitem(sys.modules, 'torch', SimpleNamespace(
        set_num_threads=lambda n: calls.append(('threads', n)),
        manual_seed=lambda n: calls.append(('seed', n)),
        use_deterministic_algorithms=lambda v: calls.append(('deterministic', v)),
        serialization=SimpleNamespace(get_unsafe_globals_in_checkpoint=scan)))
    monkeypatch.setitem(sys.modules, 'numpy', SimpleNamespace(asarray=array, random=SimpleNamespace(seed=lambda n: calls.append(('numpy_seed', n)))))
    monkeypatch.setitem(sys.modules, 'tabpfn', SimpleNamespace(TabPFNClassifier=classifier))
    assert module.load_runtime() == (classifier, array, scan)
    assert os.environ['TORCH_FORCE_WEIGHTS_ONLY_LOAD'] == '1'
    assert 'TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD' not in os.environ
    assert os.environ['HF_HUB_OFFLINE'] == '1'
    assert os.environ['HF_HUB_DISABLE_TELEMETRY'] == '1'
    assert os.environ['DO_NOT_TRACK'] == '1'
    assert calls == [('numpy_seed', module.SEED), ('threads', 1), ('seed', module.SEED), ('deterministic', True)]


def test_unsafe_pickle_globals_fail_closed(tmp_path, monkeypatch):
    monkeypatch.setattr(module, 'verify_bytes', lambda *args: {'bytes': module.SIZE, 'sha256': module.SHA256})
    def unexpected(**kwargs):
        pytest.fail('must not instantiate model with unsafe globals')
    monkeypatch.setattr(module, 'load_runtime', lambda: (unexpected, list, lambda _: ['unreviewed.global']))
    result = module.run_tabpfn(tmp_path / module.CHECKPOINT)
    assert result['status'] == 'blocked_checkpoint_globals'
    assert result['unsafe_global_count'] == 1 and 'arms' not in result


def test_unavailable_runtime_retained(tmp_path, monkeypatch):
    from importlib.metadata import PackageNotFoundError
    monkeypatch.setattr(module, 'verify_bytes', lambda *args: {})
    def missing():
        raise PackageNotFoundError('tabpfn')
    monkeypatch.setattr(module, 'load_runtime', missing)
    assert module.run_tabpfn(tmp_path / module.CHECKPOINT)['status'] == 'unavailable_runtime'


def test_execution_routes_only_development_labels_and_matches_test(tmp_path, monkeypatch):
    parts = fixture()
    widths = []
    class Classifier:
        classes_ = [0, 1]
        def __init__(self, **kwargs):
            assert kwargs['device'] == 'cpu' and kwargs['n_estimators'] == 4
            assert kwargs['model_path'] == tmp_path / module.CHECKPOINT
            assert kwargs['ignore_pretraining_limits'] is False
        def fit(self, rows, labels):
            assert labels == [0, 1] and len(rows) == 2
            widths.append(len(rows[0]))
        def predict_proba(self, rows):
            assert len(rows) == 1
            return [[.7, .3]]
    monkeypatch.setattr(module, 'verify_bytes', lambda *args: {'bytes': module.SIZE, 'sha256': module.SHA256})
    monkeypatch.setattr(module, 'load_runtime', lambda: (Classifier, list, lambda _: []))
    groups = {p: {g for g, _, _ in rows} for p, rows in parts.items()}
    monkeypatch.setattr(module, 'synthetic_partitions', lambda: (parts, groups, 0))
    monkeypatch.setattr(module, 'synthetic_scores', lambda _: {'test': {'admission_logistic': [.4], 'discharge_logistic': [.4]}})
    monkeypatch.setattr(module, 'metrics', lambda y, p: {'n': len(y), 'brier': sum((a-b)**2 for a,b in zip(y,p))/len(y)})
    def paired(y, groups, scores, contrasts):
        assert y == [0] and groups == ['d']
        assert scores['discharge_tabpfn_v2'] == [.3] and len(contrasts) == 3
        return {'groups': len(groups)}
    monkeypatch.setattr(module, 'paired_cluster_intervals', paired)
    result = module.run_tabpfn(tmp_path / module.CHECKPOINT)
    assert result['status'] == 'synthetic_runtime_executed'
    assert result['clinical_fit'] is False and result['qualification'] == 'not_qualified'
    assert result['arms']['admission_tabpfn_v2']['brier'] == pytest.approx(.09)
    assert result['bootstrap'] == {'groups': 1} and widths[0] < widths[1]
    assert 'predictions' not in result and 'patient_ids' not in result
    def broken(*args, **kwargs):
        raise RuntimeError('native failure')
    monkeypatch.setattr(module, 'load_runtime', lambda: (broken, list, lambda _: []))
    assert module.run_tabpfn(tmp_path / module.CHECKPOINT)['status'] == 'failed_native_execution'


def test_cli_records_failure_and_success(tmp_path, monkeypatch):
    import json
    import sys
    path, output = tmp_path / module.CHECKPOINT, tmp_path / 'receipt.json'
    monkeypatch.setattr(sys, 'argv', ['readmission_tabpfn', '--checkpoint', str(path), '--output', str(output)])
    monkeypatch.setattr(module, 'run_tabpfn', lambda _: {'status': 'unavailable_checkpoint'})
    with pytest.raises(SystemExit) as e:
        module.main()
    assert e.value.code == 1
    assert json.loads(output.read_text()) == {'status': 'unavailable_checkpoint'}
    monkeypatch.setattr(module, 'run_tabpfn', lambda _: {'status': 'synthetic_runtime_executed'})
    module.main()
    assert json.loads(output.read_text()) == {'status': 'synthetic_runtime_executed'}
