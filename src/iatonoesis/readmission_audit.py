"""B07 pinned public source integrity and aggregate audit; not scientific admission."""
import argparse
import csv
import hashlib
import io
import json
import tempfile
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

REVISION = '3fb7f71669f644b0e6bbd2a8069517e0c373c4bf'
SIZE = 3170254
SHA256 = 'f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a'
URL = f'https://huggingface.co/datasets/edithatogo/uci-diabetes-130-us-hospitals/resolve/{REVISION}/raw/uci-296.zip'
COLUMNS = tuple('''encounter_id patient_nbr race gender age weight admission_type_id discharge_disposition_id
admission_source_id time_in_hospital payer_code medical_specialty num_lab_procedures num_procedures num_medications
number_outpatient number_emergency number_inpatient diag_1 diag_2 diag_3 number_diagnoses max_glu_serum A1Cresult
metformin repaglinide nateglinide chlorpropamide glimepiride acetohexamide glipizide glyburide tolbutamide
pioglitazone rosiglitazone acarbose miglitol troglitazone tolazamide examide citoglipton insulin glyburide-metformin
glipizide-metformin glimepiride-pioglitazone metformin-rosiglitazone metformin-pioglitazone change diabetesMed readmitted'''.split())
LABELS = ('<30', '>30', 'NO')
SEED = 20261205


def group_partition(patient):
    bucket = int.from_bytes(hashlib.sha256(f'{SEED}:{patient}'.encode()).digest()[:8], 'big') % 100
    return 'development' if bucket < 60 else 'calibration' if bucket < 80 else 'test'


def suppress(count):
    return '1–9' if 0 < count < 10 else count


def audit_zip(path, *, expected_rows=101766):
    encounters, patients, missing = set(), Counter(), Counter()
    labels = Counter()
    preview = {p: {'rows': 0, 'patients': 0} for p in ('development', 'calibration', 'test')}
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) > 20 or sum(e.file_size for e in entries) > 50_000_000:
            raise ValueError('archive cap exceeded')
        if any(PurePosixPath(e.filename).is_absolute() or '..' in PurePosixPath(e.filename).parts or '\\' in e.filename for e in entries):
            raise ValueError('unsafe archive path')
        matches = [e for e in entries if PurePosixPath(e.filename).name == 'diabetic_data.csv' and not e.is_dir()]
        if len(matches) != 1:
            raise ValueError('expected exactly one encounter CSV')
        with archive.open(matches[0]) as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            if tuple(next(reader, [])) != COLUMNS:
                raise ValueError('unexpected encounter schema')
            for values in reader:
                if len(values) != len(COLUMNS) or len(encounters) >= expected_rows:
                    raise ValueError('unexpected encounter row width or count')
                encounter, patient, label = values[0], values[1], values[-1]
                if not all(v.isascii() and v.isdecimal() and str(int(v)) == v for v in (encounter, patient)):
                    raise ValueError('invalid encounter or patient identifier')
                if encounter in encounters or label not in LABELS:
                    raise ValueError('duplicate encounter or invalid outcome')
                encounters.add(encounter)
                partition = preview[group_partition(patient)]
                partition['rows'] += 1
                partition['patients'] += patient not in patients
                patients[patient] += 1
                labels[label] += 1
                missing.update(c for c, v in zip(COLUMNS, values, strict=True) if v in ('', '?'))
    if len(encounters) != expected_rows:
        raise ValueError('unexpected encounter count')
    return {'rows': len(encounters), 'columns': len(COLUMNS), 'patients': len(patients),
            'repeat_patients': suppress(sum(n > 1 for n in patients.values())),
            'outcomes': {label: suppress(labels[label]) for label in LABELS},
            'missing': {c: suppress(missing[c]) for c in COLUMNS},
            'partition_preview': preview, 'seed': SEED, 'status': 'structural_audit_only',
            'qualification': 'not_qualified', 'eligibility_and_split_frozen': False}


def main():
    from .dataset_audit import _download, verify_bytes

    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archive', type=Path)
    source.add_argument('--download', action='store_true')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = {'schema_version': '0.1.0', 'benchmark': 'B07', 'revision': REVISION,
              'source': URL, 'qualification': 'not_qualified', 'official_source_comparison': 'pending'}
    try:
        with tempfile.TemporaryDirectory() as directory:
            path = args.archive or Path(directory) / 'source.zip'
            if args.download:
                _download(URL, path, SIZE)
            result['integrity'] = verify_bytes(path, SIZE, SHA256)
            result.update(audit_zip(path))
    except Exception as exc:
        result.update(status='failed', error_type=type(exc).__name__)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    if result['status'] == 'failed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
