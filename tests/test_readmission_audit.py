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
