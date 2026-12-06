import copy
import pytest

from iatonoesis import hospital_outcomes_transport as m


def test_source_family_and_task_compatibility_gates():
    sources = m.generated_sources()
    assert len(sources) == 3
    m.check_compatible(sources, 'readmission')
    changed = copy.deepcopy(sources)
    changed[1]['family'] = changed[0]['family']
    with pytest.raises(ValueError, match='independent source families'):
        m.check_compatible(changed, 'readmission')
    changed = copy.deepcopy(sources)
    changed[1]['tasks']['readmission']['horizon'] = '90 days'
    with pytest.raises(ValueError, match='task definitions'):
        m.check_compatible(changed, 'readmission')
    changed = copy.deepcopy(sources)
    changed[0]['scope'] = 'clinical'
    with pytest.raises(ValueError, match='synthetic only'):
        m.check_compatible(changed, 'readmission')


def test_fit_uses_only_development_groups_and_equal_budget():
    sources = m.generated_sources()
    local = m.fit_sources(sources[:1], 'readmission', 30)
    pooled = m.fit_sources(sources[1:], 'readmission', 30)
    assert local['training_rows'] == pooled['training_rows'] == 60
    assert sum(local['training_groups'].values()) == sum(pooled['training_groups'].values()) == 30
    assert set(pooled['training_groups']) == {s['family'] for s in sources[1:]}
    changed = copy.deepcopy(sources[0])
    # Alter every calibration/test label without altering the development model.
    for split in ('calibration', 'test'):
        for row in changed['partitions'][split]:
            row['labels']['readmission'] = 1 - row['labels']['readmission']
    assert m.fit_sources([changed], 'readmission', 30) == local
    with pytest.raises(ValueError, match='group budget'):
        m.fit_sources(sources[1:], 'readmission', 31)


def test_duplicate_group_across_partitions_rejected():
    sources = m.generated_sources()
    source = sources[0]
    source['partitions']['test'].append(source['partitions']['development'][0])
    with pytest.raises(ValueError, match='group overlap'):
        m.check_compatible(sources, 'readmission')


def test_cross_source_results_matched_and_recalibration_separate():
    result = m.run()
    assert result['scope'] == 'synthetic_engineering_only'
    assert result['clinical_fit'] is False and result['clinical_pooling_authorised'] is False
    assert set(result['tasks']) == {'readmission', 'prolonged_stay'}
    for task in result['tasks'].values():
        assert set(task['budgets']) == {'30', '60'}
        for budget, targets in task['budgets'].items():
            for target, report in targets.items():
                assert report['test_groups'] > 0
                assert set(report['arms']['pooled_external']['training_groups']) == set(targets) - {target}
                assert report['arms']['local']['training_groups'] == {target: int(budget)}
                assert all(a['n'] == report['test_rows'] for a in report['arms'].values() if a['status'] == 'evaluated')
                for name, arm in report['arms'].items():
                    if arm['status'] != 'evaluated':
                        continue
                    assert sum(arm['training_groups'].values()) == int(budget)
                    assert arm['training_rows'] == 2 * int(budget)
                    assert arm['target_calibration_groups'] == (30 if name == 'pooled_recalibrated' else 0)
                if budget == '60':
                    assert report['bootstrap']['groups'] == report['test_groups']
                    assert 'pooled_external_minus_local' in report['bootstrap']['comparisons']
                    assert report['subgroups']['status'] in ('released_synthetic_only', 'withheld_insufficient_group_or_class_support')
        assert task['macro_source_summary']['60']['pooled_external']['sources'] == 3
    assert 'person_ids' not in result and 'predictions' not in result
