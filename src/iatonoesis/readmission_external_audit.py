"""Bounded aggregate-only audit of the independent RD02 source files."""
import argparse
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

SOURCE = 'https://zenodo.org/records/5022301'
DOI = '10.5061/dryad.qnk98sfcm'
FILES = {'2015_inpatient_survey_data.xlsx': '949c7061c2440acdec2883494f64a150',
         'README_for_2015_HANDOVER_INPATIENT_DATA_FILES.txt': 'aac3003952916510b49c28572beb764f'}
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def verify_file(path, expected_md5):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_000_000:
        raise ValueError('source file cap exceeded or invalid path')
    data = path.read_bytes()
    md5 = hashlib.md5(data, usedforsecurity=False).hexdigest()
    if md5 != expected_md5:
        raise ValueError('publisher checksum mismatch')
    return dict(bytes=len(data), publisher_md5=md5, sha256=hashlib.sha256(data).hexdigest())


def workbook_structure(path):
    rows, widths, formulas = [], [], 0
    with zipfile.ZipFile(path) as z:
        members = z.infolist()
        if len(members) > 300 or sum(m.file_size for m in members) > 20_000_000:
            raise ValueError('workbook expansion cap exceeded')
        names = set()
        for member in members:
            name = PurePosixPath(member.filename)
            if (name.is_absolute() or '..' in name.parts or '\\' in member.filename
                    or member.filename in names or member.flag_bits & 1):
                raise ValueError('unsafe or duplicate archive member')
            names.add(member.filename)
        sheets = sorted(n for n in names if re.fullmatch(r'xl/worksheets/sheet\d+\.xml', n))
        if not sheets:
            raise ValueError('no worksheets')
        for name in sheets:
            data = z.read(name)
            if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
                raise ValueError('unexpected XML declaration')
            root = ET.fromstring(data)
            if root.tag != NS+'worksheet':
                raise ValueError('unexpected worksheet root')
            counts = []
            for row in root.findall(f'{NS}sheetData/{NS}row'):
                cells = row.findall(NS+'c')
                count = sum(any(c.find(NS+tag) is not None for tag in ('v', 'is', 'f')) for c in cells)
                formulas += sum(c.find(NS+'f') is not None for c in cells)
                if count:
                    counts.append(count)
            rows.append(len(counts))
            widths.append(max(counts, default=0))
    return dict(worksheets=len(sheets), nonempty_rows_per_sheet=rows,
                max_populated_cells_per_row=widths, formula_cells=formulas,
                external_link_parts=sum(n.startswith('xl/externalLinks/') for n in names))


def audit(root):
    receipt = dict(source=SOURCE, doi=DOI, scope='aggregate_structure_only',
                   reported_license='CC0-1.0', status='failed', qualification='not_admitted',
                   raw_data_retained=False, clinical_fit=False)
    try:
        receipt['files'] = {name: verify_file(root/name, md5) for name, md5 in FILES.items()}
        receipt['workbook'] = workbook_structure(root/'2015_inpatient_survey_data.xlsx')
        receipt.update(status='structural_audit_passed',
                       limitation='Populated XML rows may include headers, tables or nonpatient material; no cohort count or endpoint inferred. Privacy and variable dictionary review pending.')
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
        receipt['error_type'] = type(exc).__name__
    return receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    result = audit(args.directory)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    if result['status'] != 'structural_audit_passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
