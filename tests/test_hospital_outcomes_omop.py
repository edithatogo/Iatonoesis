import csv
import hashlib

import pytest

from iatonoesis import hospital_outcomes_omop as m


def uci(**overrides):
    row = dict(patient_nbr='12', encounter_id='34', age='[50-60)', admission_type_id='1',
               admission_source_id='17', number_outpatient='0', number_emergency='1',
               number_inpatient='2', time_in_hospital='7', num_lab_procedures='30',
               num_procedures='1', num_medications='10', max_glu_serum='None', A1Cresult='None',
               insulin='Steady', metformin='No', change='No', diabetesMed='Yes',
               diag_1='428', diag_2='250.00', diag_3='?', discharge_disposition_id='1', readmitted='<30')
    row.update(overrides)
    return row


def test_projection_keeps_source_semantics_and_separate_feature_views():
    p = m.uci_projection(uci())
    assert p['person_key'] == ['B07', '12'] and p['encounter_key'] == ['B07', '34']
    assert p['representation'] == 'omop_aligned_projection' and not p['cdm_conformant']
    assert p['date_precision'] == 'none' and p['visit_start_date'] is None and p['visit_end_date'] is None
    assert p['diagnoses'][0] == {'position': 'diag_1', 'source_value': '428', 'standard_concept_id': None}
    assert p['diagnoses'][2]['source_value'] is None
    assert p['diabetes_cohort'] == 'source_selected_diabetes'
    assert p['admission_features']['admission_source_id'] == '__UNKNOWN__'
    assert 'time_in_hospital' not in p['admission_features']
    assert p['discharge_features']['A1Cresult'] == '__NOT_MEASURED__'
    assert p['outcomes']['recorded_readmission_lt30'] == 1
    assert p['outcomes']['recorded_stay_days'] == 7
    assert m.uci_projection(uci(encounter_id='35'))['partition'] == p['partition']


@pytest.mark.parametrize('code,expired', [('11', 1), ('13', 0), ('18', None), ('9', None)])
def test_endpoint_eligibility_is_not_readmission_cohort(code, expired):
    p = m.uci_projection(uci(discharge_disposition_id=code))
    assert p['outcomes']['recorded_readmission_lt30'] is None
    assert p['outcomes']['expired_disposition'] == expired


@pytest.mark.parametrize('overrides', [{'patient_nbr':'?'}, {'encounter_id':'001'}, {'readmitted':'bad'}])
def test_projection_rejects_invalid_keys_and_labels(overrides):
    with pytest.raises(ValueError):
        m.uci_projection(uci(**overrides))


def write_table(root, name, header, rows):
    path = root / (name+'.csv')
    with path.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def demo(root):
    write_table(root, 'person', ['person_id'], [['1'], ['2']])
    write_table(root, 'visit_occurrence', ['visit_occurrence_id','person_id','visit_start_date','visit_end_date'],
                [['4','1','2020-01-01','2020-01-02'], ['5','2','2020-01-04','2020-01-03']])
    write_table(root, 'observation_period', ['observation_period_id','person_id','observation_period_start_date','observation_period_end_date'],
                [['6','1','2020-01-01','2020-01-03']])
    write_table(root, 'condition_occurrence', ['condition_occurrence_id','person_id','visit_occurrence_id','condition_concept_id'],
                [['8','1','4','0'], ['9','2','4','123']])
    write_table(root, 'cdm_source', ['cdm_version'], [['5.3.1']])
    manifest = root/'SHA256SUMS.txt'
    manifest.write_text(''.join(hashlib.sha256((root/f'{name}.csv').read_bytes()).hexdigest()+'  ./1_omop_data_csv/'+name+'.csv\n' for name in m.TABLES))
    return manifest


def test_demo_audit_preserves_source_version_and_detects_failures(tmp_path):
    demo(tmp_path)
    r = m.audit_mimic(tmp_path, expected_people=2)
    assert r['cdm_version_reported'] == '5.3.1' and r['cdm_conformance'] == 'not_established'
    assert r['person_count'] == 2 and r['tables']['visit_occurrence']['invalid_date_order'] == '1–9'
    assert r['tables']['condition_occurrence']['visit_person_mismatch'] == '1–9'
    assert r['tables']['condition_occurrence']['zero_concept'] == '1–9'
    assert r['scope'] == 'interoperability_smoke_only' and not r['raw_records_in_receipt']
    assert 'person_ids' not in r and len(r['verified_files']) == len(m.TABLES)


def test_checksum_failure_and_invalid_manifest(tmp_path):
    manifest = demo(tmp_path)
    (tmp_path/'person.csv').write_text('changed')
    with pytest.raises(ValueError, match='integrity'):
        m.audit_mimic(tmp_path, expected_people=2)
    demo(tmp_path)
    manifest.write_text(manifest.read_text() + manifest.read_text())
    with pytest.raises(ValueError, match='duplicate'):
        m.audit_mimic(tmp_path, expected_people=2)


def test_table_shape_and_person_count_fail_closed(tmp_path):
    demo(tmp_path)
    with pytest.raises(ValueError, match='person count'):
        m.audit_mimic(tmp_path, expected_people=100)
    p = write_table(tmp_path,'bad',['person_id'],[['1','2']])
    with pytest.raises(ValueError, match='row width'):
        list(m.table_rows(p, {'person_id'}))
    with pytest.raises(ValueError, match='schema'):
        list(m.table_rows(p, {'visit_occurrence_id'}))


def test_aggregate_projection_preserves_eligibility_without_record_output():
    rows = [uci(), uci(encounter_id='35', discharge_disposition_id='11'),
            uci(encounter_id='36', discharge_disposition_id='18')]
    result = m.aggregate_uci(rows)
    assert result['rows'] == 3 and result['person_groups'] == 1
    assert result['eligible']['recorded_readmission_lt30'] == '1–9'
    assert result['eligible']['expired_disposition'] == '1–9'
    assert result['standard_concepts_mapped'] == 0 and not result['cdm_conformant']
    assert not result['raw_records_in_receipt']
    assert 'person_key' not in result and 'diagnoses' not in result
    with pytest.raises(ValueError, match='empty'):
        m.aggregate_uci([])


def test_manifest_missing_entries_and_invalid_date(tmp_path):
    manifest = demo(tmp_path)
    lines = manifest.read_text().splitlines()
    manifest.write_text('ignored comment\n' + '\n'.join(lines[:-1])+'\n')
    with pytest.raises(ValueError, match='incomplete'):
        m.audit_mimic(tmp_path, expected_people=2)
    assert m._date_checks({'visit_start_date':'', 'visit_end_date':'2020-01-01'}, 'visit_') == 'missing_or_invalid_date'
    assert m._date_checks({'visit_start_date':'2020-01-01', 'visit_end_date':'2020-01-01'}, 'visit_') == 'valid_dates'
    with pytest.raises(ValueError):
        m.read_limited(tmp_path/'absent')


def test_cli_success_and_failure(tmp_path, monkeypatch):
    import json
    import sys
    output = tmp_path/'receipt.json'
    monkeypatch.setattr(sys, 'argv', ['omop', 'mimic', str(tmp_path), str(output)])
    with pytest.raises(SystemExit) as exc:
        m.main()
    assert exc.value.code == 1 and json.loads(output.read_text())['status'] == 'failed'
    demo(tmp_path)
    real = m.audit_mimic
    monkeypatch.setattr(m, 'audit_mimic', lambda p: real(p, expected_people=2))
    m.main()
    assert json.loads(output.read_text())['status'] == 'structural_audit_completed'
    monkeypatch.setattr(sys, 'argv', ['omop', 'uci', str(tmp_path), str(output)])
    monkeypatch.setattr(m, 'audit_uci', lambda p: m.aggregate_uci([uci()]))
    m.main()
    assert json.loads(output.read_text())['status'] == 'projection_audit_completed'


def test_duplicate_encounter_rejected():
    with pytest.raises(ValueError, match='duplicate encounter'):
        m.aggregate_uci([uci(), uci()])


def test_invalid_cdm_version_metadata(tmp_path):
    demo(tmp_path)
    p = write_table(tmp_path, 'cdm_source', ['cdm_version'], [['unknown version']])
    manifest = tmp_path/'SHA256SUMS.txt'
    lines = [l for l in manifest.read_text().splitlines() if not l.endswith('/cdm_source.csv')]
    lines.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  ./1_omop_data_csv/cdm_source.csv')
    manifest.write_text('\n'.join(lines)+'\n')
    with pytest.raises(ValueError, match='version'):
        m.audit_mimic(tmp_path, expected_people=2)


def test_uci_archive_receipt_and_reconciliation(tmp_path, monkeypatch):
    import zipfile
    from iatonoesis import readmission_audit, readmission_cohort
    row = uci()
    raw = tmp_path/'diabetic_data.csv'
    with raw.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(row))
        writer.writeheader()
        writer.writerow(row)
    archive = tmp_path/'source.zip'
    with zipfile.ZipFile(archive,'w') as z:
        z.write(raw, raw.name)
    monkeypatch.setattr(readmission_audit, 'audit_zip', lambda p: {'rows': 1, 'patients': 1}, raising=False)
    monkeypatch.setattr(readmission_cohort, 'verify_official', lambda p: {'bytes': p.stat().st_size}, raising=False)
    monkeypatch.setattr(readmission_cohort, 'member', lambda z, n: n, raising=False)
    monkeypatch.setattr(readmission_cohort, 'read_mapping', lambda z: {}, raising=False)
    assert m.audit_uci(archive)['rows'] == 1
    monkeypatch.setattr(readmission_audit, 'audit_zip', lambda p: {'rows': 2, 'patients': 1})
    with pytest.raises(ValueError, match='denominator'):
        m.audit_uci(archive)
