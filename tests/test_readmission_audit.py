import csv
import io
import zipfile

import pytest

from iatonoesis.readmission_audit import COLUMNS, audit_zip, group_partition


def archive(tmp_path, rows, *, columns=COLUMNS, member='diabetic_data.csv'):
    path = tmp_path / 'source.zip'
    stream = io.StringIO(newline='')
    writer = csv.writer(stream)
    writer.writerow(columns)
    writer.writerows(rows)
    with zipfile.ZipFile(path, 'w') as out:
        out.writestr(member, stream.getvalue())
    return path


def row(encounter, patient, outcome, **values):
    return [dict(encounter_id=encounter, patient_nbr=patient, readmitted=outcome, **values).get(c, '?') for c in COLUMNS]


def test_aggregate_and_repeat_patient_groups(tmp_path):
    path = archive(tmp_path, [row('11', '1', '<30'), row('12', '1', 'NO'), row('13', '2', '>30')])
    result = audit_zip(path, expected_rows=3)
    assert result['rows'] == 3 and result['patients'] == 2
    assert result['repeat_patients'] == '1–9'
    assert sum(p['rows'] for p in result['partition_preview'].values()) == 3
    assert result['partition_preview'][group_partition('1')]['rows'] >= 2
    assert 'patient_nbr' not in result['partition_preview']
    assert result['qualification'] == 'not_qualified'


@pytest.mark.parametrize('rows', [
    [row('11', '1', '<30'), row('11', '2', 'NO')],
    [row('11', '?', '<30')],
    [row('11', '1', 'invalid')],
    [row('11', '1', 'NO')[:-1]],
])
def test_invalid_source_rejected(tmp_path, rows):
    with pytest.raises(ValueError):
        audit_zip(archive(tmp_path, rows), expected_rows=len(rows))


def test_unsafe_zip_and_count_mismatch_rejected(tmp_path):
    rows = [row('11', '1', 'NO')]
    with pytest.raises(ValueError):
        audit_zip(archive(tmp_path, rows, member='../diabetic_data.csv'), expected_rows=1)
    with pytest.raises(ValueError):
        audit_zip(archive(tmp_path, rows), expected_rows=2)


@pytest.mark.parametrize('download', [False, True])
def test_cli_emits_verified_aggregate_only(tmp_path, monkeypatch, download):
    import hashlib
    import json
    import shutil
    import sys

    from iatonoesis import dataset_audit, readmission_audit

    path = archive(tmp_path, [row('11', '1', '<30')])
    output = tmp_path / 'receipt.json'
    monkeypatch.setattr(readmission_audit, 'SIZE', path.stat().st_size)
    monkeypatch.setattr(readmission_audit, 'SHA256', hashlib.sha256(path.read_bytes()).hexdigest())
    monkeypatch.setattr(readmission_audit, 'audit_zip', lambda p: audit_zip(p, expected_rows=1))
    monkeypatch.setattr(dataset_audit, '_download', lambda url, destination, cap: shutil.copyfile(path, destination))
    args = ['--download'] if download else ['--archive', str(path)]
    monkeypatch.setattr(sys, 'argv', ['readmission_audit', *args, '--output', str(output)])
    readmission_audit.main()
    receipt = json.loads(output.read_text())
    assert receipt['status'] == 'structural_audit_only'
    assert receipt['rows'] == 1 and receipt['integrity']['sha256'] == readmission_audit.SHA256
    assert receipt['official_source_comparison'] == 'pending'
    assert receipt['qualification'] == 'not_qualified'


def test_cli_fails_closed_on_digest_mismatch(tmp_path, monkeypatch):
    import json
    import sys

    from iatonoesis import readmission_audit

    path = archive(tmp_path, [row('11', '1', '<30')])
    output = tmp_path / 'receipt.json'
    monkeypatch.setattr(readmission_audit, 'SIZE', path.stat().st_size)
    monkeypatch.setattr(readmission_audit, 'SHA256', '0' * 64)
    monkeypatch.setattr(sys, 'argv', ['readmission_audit', '--archive', str(path), '--output', str(output)])
    with pytest.raises(SystemExit) as err:
        readmission_audit.main()
    assert err.value.code == 1
    receipt = json.loads(output.read_text())
    assert receipt['status'] == 'failed' and receipt['error_type'] == 'ValueError'
    assert 'rows' not in receipt and 'integrity' not in receipt


def test_bad_schema_rejected(tmp_path):
    with pytest.raises(ValueError, match='schema'):
        audit_zip(archive(tmp_path, [], columns=COLUMNS[:-1]), expected_rows=0)
