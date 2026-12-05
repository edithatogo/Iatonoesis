import hashlib
import zipfile
import pytest
from iatonoesis.readmission_external_audit import verify_file, workbook_structure


def test_source_integrity(tmp_path):
    p = tmp_path/'source.txt'
    p.write_bytes(b'public data')
    md5 = hashlib.md5(p.read_bytes(), usedforsecurity=False).hexdigest()
    assert verify_file(p, md5)['sha256'] == hashlib.sha256(p.read_bytes()).hexdigest()
    with pytest.raises(ValueError):
        verify_file(p, '0'*32)


def test_only_structure_no_contents(tmp_path):
    p = tmp_path/'cohort.xlsx'
    with zipfile.ZipFile(p, 'w') as z:
        z.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row><c t="inlineStr"><is><t>secret test text</t></is></c><c><v>1</v></c></row><row><c><f>A1</f><v>1</v></c></row><row/></sheetData></worksheet>')
    r = workbook_structure(p)
    assert r['worksheets'] == 1
    assert r['nonempty_rows_per_sheet'] == [2]
    assert r['max_populated_cells_per_row'] == [2]
    assert r['formula_cells'] == 1
    assert 'secret' not in str(r) and 'A1' not in str(r)


@pytest.mark.parametrize('path,content', [('../bad.xml', '<x/>'), ('xl/worksheets/sheet1.xml', '<!DOCTYPE x [<!ENTITY e "bad">]><x>&e;</x>')])
def test_unsafe_workbook_fails_closed(tmp_path, path, content):
    p = tmp_path/'bad.xlsx'
    with zipfile.ZipFile(p, 'w') as z:
        z.writestr(path, content)
    with pytest.raises(ValueError):
        workbook_structure(p)


def test_audit_cli_preserves_failure_and_success(tmp_path, monkeypatch):
    import json
    import sys
    from iatonoesis import readmission_external_audit as module
    xlsx = tmp_path/'2015_inpatient_survey_data.xlsx'
    with zipfile.ZipFile(xlsx, 'w') as z:
        z.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData/></worksheet>')
    readme = tmp_path/'readme.txt'
    readme.write_text('synthetic documentation')
    monkeypatch.setattr(module, 'FILES', {p.name: hashlib.md5(p.read_bytes(), usedforsecurity=False).hexdigest() for p in (xlsx, readme)})
    output = tmp_path/'receipt.json'
    monkeypatch.setattr(sys, 'argv', ['audit', str(tmp_path), str(output)])
    module.main()
    assert json.loads(output.read_text())['status'] == 'structural_audit_passed'
    readme.unlink()
    with pytest.raises(SystemExit):
        module.main()
    assert json.loads(output.read_text())['status'] == 'failed'


def test_missing_sheets_and_resource_caps(tmp_path):
    p = tmp_path/'bad.xlsx'
    with zipfile.ZipFile(p, 'w') as z:
        z.writestr('xl/workbook.xml', '<x/>')
    with pytest.raises(ValueError):
        workbook_structure(p)
    with zipfile.ZipFile(p, 'w') as z:
        z.writestr('xl/worksheets/sheet1.xml', '<notworksheet/>')
    with pytest.raises(ValueError):
        workbook_structure(p)
    with zipfile.ZipFile(p, 'w') as z:
        for i in range(301):
            z.writestr(str(i), '')
    with pytest.raises(ValueError):
        workbook_structure(p)
