import copy

import pytest

from iatonoesis import hospital_outcomes_partial_pooling as m
from iatonoesis.hospital_outcomes_transport import generated_sources, fit_sources, predict


def test_same_mixed_sample_and_penalised_source_offsets():
    sources = generated_sources()
    fit = m.fit_mixed(sources, 'readmission', 30)
    assert fit['training_groups'] == {s['family']: 10 for s in sources}
    assert fit['training_rows'] == 60
    assert fit['complete'] == fit_sources(sources, 'readmission', 30)['weights']
    assert all('source:' + s['family'] in fit['partial'] for s in sources)
    assert not any(k.startswith('source:') for k in fit['complete'])
    target = sources[0]
    rows = target['partitions']['test']
    assert m.predict_mixed(fit, target['family'], rows, partial=False) == predict(fit_sources(sources, 'readmission', 30), rows)
    assert m.predict_mixed(fit, target['family'], rows, partial=True) != m.predict_mixed(fit, target['family'], rows, partial=False)
    with pytest.raises(ValueError, match='unknown source'):
        m.predict_mixed(fit, 'unseen', rows, partial=True)
    with pytest.raises(ValueError, match='namespace'):
        m.predict_mixed(fit, sources[1]['family'], rows, partial=True)


def test_development_only_and_scope_gates():
    sources = generated_sources()
    fit = m.fit_mixed(sources, 'prolonged_stay', 30)
    changed = copy.deepcopy(sources)
    for s in changed:
        for partition in ('calibration', 'test'):
            for r in s['partitions'][partition]:
                r['labels']['prolonged_stay'] ^= 1
    assert m.fit_mixed(changed, 'prolonged_stay', 30) == fit
    changed[0]['scope'] = 'clinical'
    with pytest.raises(ValueError, match='synthetic only'):
        m.fit_mixed(changed, 'prolonged_stay', 30)
    with pytest.raises(ValueError, match='group budget'):
        m.fit_mixed(sources, 'prolonged_stay', 31)


def test_matched_receipt_and_source_aware_contrasts():
    r = m.run()
    assert r['scope'] == 'synthetic_engineering_only' and not r['clinical_fit']
    assert r['clinical_pooling_authorised'] is False
    for task in r['tasks'].values():
        for budget, targets in task['budgets'].items():
            for family, report in targets.items():
                arms = report['arms']
                assert arms['local']['target_development_groups'] == int(budget)
                assert arms['pooled_external']['target_development_groups'] == 0
                assert arms['mixed_complete']['target_development_groups'] == int(budget)//3
                assert arms['mixed_partial']['training_groups'] == arms['mixed_complete']['training_groups']
                for arm in arms.values():
                    assert sum(arm['training_groups'].values()) == int(budget)
                    assert arm['training_rows'] == int(budget)*2 and arm['n'] == report['test_rows']
                    assert arm['target_calibration_groups'] == 0
                if budget == '60':
                    assert 'mixed_partial_minus_mixed_complete' in report['bootstrap']['comparisons']
                    assert report['bootstrap']['groups'] == report['test_groups']
        assert task['macro_source_summary']['60']['mixed_partial']['sources'] == 3
    assert 'predictions' not in r and 'person_ids' not in r
