import csv
import io
import zipfile

import pytest

from iatonoesis.readmission_audit import COLUMNS
from iatonoesis.readmission_cohort import classify_discharge, feature_vector, cohort_audit, verify_official


def test_discharge_status_and_transfer_policy():
    assert classify_discharge('11') == 'death'
    assert classify_discharge('19') == 'death'
    assert classify_discharge('13') == 'hospice'
    assert classify_discharge('18') == 'unknown'
    assert classify_discharge('9') == 'not_completed'
    assert classify_discharge('1') == 'community'
    assert classify_discharge('2') == 'other_live'
    with pytest.raises(ValueError):
        classify_discharge('99')


def test_feature_allowlist_distinguishes_unknown_and_unmeasured():
    row = dict.fromkeys(COLUMNS, '?')
    row.update(A1Cresult='None', max_glu_serum='Norm', admission_type_id='6',
               admission_source_id='17', readmitted='<30', patient_nbr='123',
               discharge_disposition_id='11', race='Caucasian')
    v = feature_vector(row)
    assert v['A1Cresult'] == '__NOT_MEASURED__'
    assert v['max_glu_serum'] == 'Norm'
    assert v['admission_type_id'] == v['admission_source_id'] == '__UNKNOWN__'
    assert not {'patient_nbr', 'encounter_id', 'readmitted', 'discharge_disposition_id', 'race', 'gender'} & v.keys()
    assert set(feature_vector(row, admission_only=True)) < v.keys()


def test_official_integrity_mismatch_fails_closed(tmp_path):
    path = tmp_path / 'wrong.zip'
    path.write_bytes(b'wrong')
    with pytest.raises(ValueError, match='integrity'):
        verify_official(path)


def fixture_zip(tmp_path, *, invalid_mapping=False, invalid_code=False):
    from iatonoesis.readmission_cohort import MISSING_CODES, DEATH, HOSPICE, COMMUNITY
    p = tmp_path / 'fixture.zip'
    mapping = io.StringIO(newline='')
    writer = csv.writer(mapping)
    for field, missing in MISSING_CODES.items():
        writer.writerow([field, 'description'])
        keys = {str(i) for i in range(1, 31)} if field == 'discharge_disposition_id' else missing | {'1'}
        for key in sorted(keys):
            desc = 'other live'
            if key in missing:
                desc = 'NULL'
            if field == 'discharge_disposition_id':
                if key in DEATH:
                    desc = 'Expired'
                elif key in HOSPICE:
                    desc = 'Hospice / home'
                elif key in COMMUNITY:
                    desc = 'Left AMA' if key == '7' else 'Discharged to home'
                elif key == '9':
                    desc = 'Admitted as an inpatient to this hospital'
                elif key == '12':
                    desc = 'Still patient or expected to return'
                if key == '11' and invalid_mapping:
                    desc = 'alive'
            writer.writerow([key, desc])
        writer.writerow(['', ''])
    data = io.StringIO(newline='')
    writer = csv.DictWriter(data, fieldnames=COLUMNS)
    writer.writeheader()
    for i, (patient, status) in enumerate([('1', '1'), ('1', '2'), ('2', '13'), ('3', '11'), ('4', '18'), ('5', '9'), ('6', '1')], 1):
        row = dict.fromkeys(COLUMNS, '?')
        row.update(encounter_id=str(i), patient_nbr=patient, readmitted='NO', admission_type_id='1',
                   admission_source_id='99' if invalid_code else '17', discharge_disposition_id=status,
                   A1Cresult='None', max_glu_serum='Norm')
        writer.writerow(row)
    with zipfile.ZipFile(p, 'w') as archive:
        archive.writestr('IDS_mapping.csv', mapping.getvalue())
        archive.writestr('diabetic_data.csv', data.getvalue())
    return p


def test_cohort_and_leakage_audit(tmp_path):
    result = cohort_audit(fixture_zip(tmp_path), expected_rows=7)
    assert result['candidate_eligible_rows'] == 3
    assert result['community_only_rows'] == 2
    assert result['patient_group_overlap'] == 0
    assert sum(x['patients'] for x in result['candidate_partitions'].values()) == 2
    assert result['feature_signatures_shared_by_patients'] == '1–9'
    assert not result['eligibility_and_split_frozen'] and not result['model_fit']


@pytest.mark.parametrize('kwargs', [{'invalid_mapping': True}, {'invalid_code': True}])
def test_dictionary_conflict_fails_closed(tmp_path, kwargs):
    with pytest.raises(ValueError):
        cohort_audit(fixture_zip(tmp_path, **kwargs), expected_rows=7)


def test_cli_receipt_success_and_failure(tmp_path, monkeypatch):
    import sys
    import json
    from iatonoesis import readmission_cohort as module
    path = fixture_zip(tmp_path)
    output = tmp_path / 'receipt.json'
    monkeypatch.setattr(module, 'verify_official', lambda p: {'bytes': p.stat().st_size})
    monkeypatch.setattr(module, 'cohort_audit', lambda p: cohort_audit(p, expected_rows=7))
    monkeypatch.setattr(sys, 'argv', ['cohort', '--official-archive', str(path), '--output', str(output)])
    module.main()
    receipt = json.loads(output.read_text())
    assert receipt['status'] == 'candidate_cohort_audit_only' and not receipt['model_fit']
    monkeypatch.setattr(module, 'verify_official', lambda p: verify_official(p))
    with pytest.raises(SystemExit) as err:
        module.main()
    assert err.value.code == 1 and json.loads(output.read_text())['status'] == 'failed'
