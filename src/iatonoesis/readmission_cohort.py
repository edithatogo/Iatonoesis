"""B07 official-source and candidate cohort audit; aggregate only, no model fitting."""
import argparse
import csv
import io
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

from .dataset_audit import verify_bytes
from .readmission_audit import COLUMNS, SEED, SHA256, SIZE, audit_zip, group_partition, suppress

OFFICIAL = 'https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip'
DEATH = frozenset(('11', '19', '20', '21'))
HOSPICE = frozenset(('13', '14'))
UNKNOWN = frozenset(('18', '25', '26'))
NOT_COMPLETED = frozenset(('9', '12'))
COMMUNITY = frozenset(('1', '6', '7', '8'))
MISSING_CODES = {'admission_type_id': frozenset(('5', '6', '8')),
                 'admission_source_id': frozenset(('9', '15', '17', '20', '21')),
                 'discharge_disposition_id': UNKNOWN}
ADMISSION_FEATURES = ('age', 'admission_type_id', 'admission_source_id',
                      'number_outpatient', 'number_emergency', 'number_inpatient')
DISCHARGE_FEATURES = ADMISSION_FEATURES + (
    'time_in_hospital', 'num_lab_procedures', 'num_procedures', 'num_medications',
    'max_glu_serum', 'A1Cresult', 'insulin', 'metformin', 'change', 'diabetesMed')


def classify_discharge(code):
    for name, codes in (('death', DEATH), ('hospice', HOSPICE), ('unknown', UNKNOWN),
                        ('not_completed', NOT_COMPLETED), ('community', COMMUNITY)):
        if code in codes:
            return name
    if code in {str(i) for i in range(1, 31)}:
        return 'other_live'
    raise ValueError('unrecognized discharge disposition')


def feature_vector(row, *, admission_only=False):
    out = {}
    for field in ADMISSION_FEATURES if admission_only else DISCHARGE_FEATURES:
        value = row[field]
        if value in ('', '?') or value in MISSING_CODES.get(field, ()):
            value = '__UNKNOWN__'
        elif field in ('A1Cresult', 'max_glu_serum') and value == 'None':
            value = '__NOT_MEASURED__'
        out[field] = value
    return out


def verify_official(path):
    return verify_bytes(path, SIZE, SHA256)


def member(archive, name):
    matches = [e for e in archive.infolist() if PurePosixPath(e.filename).name.casefold() == name.casefold() and not e.is_dir()]
    if len(matches) != 1:
        raise ValueError('expected one archive member')
    return matches[0]


def read_mapping(archive):
    mappings = {field: {} for field in MISSING_CODES}
    with archive.open(member(archive, 'IDS_mapping.csv')) as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as stream:
        field = None
        for cells in csv.reader(stream):
            if not cells or not any(x.strip() for x in cells):
                continue
            key = cells[0].strip()
            if key in mappings:
                field = key
            elif field is None or not key.isdecimal() or key in mappings[field] or len(cells) < 2:
                raise ValueError('unexpected mapping row')
            else:
                mappings[field][key] = ','.join(cells[1:]).strip().casefold()
    for field, codes in MISSING_CODES.items():
        missing = {k for k, v in mappings[field].items() if v in ('null', 'not available', 'not mapped', 'unknown/invalid')}
        if missing != codes:
            raise ValueError('coded missingness dictionary mismatch')
    discharge = mappings['discharge_disposition_id']
    if (set(discharge) != {str(i) for i in range(1, 31)} or
            {k for k, v in discharge.items() if 'expired' in v} != DEATH or
            {k for k, v in discharge.items() if 'hospice' in v and 'expired' not in v} != HOSPICE or
            not all(term in discharge[k] for k, term in (('9', 'admitted as an inpatient'), ('12', 'still patient'), ('1', 'home'), ('6', 'home'), ('7', 'ama'), ('8', 'home')))):
        raise ValueError('discharge eligibility dictionary mismatch')
    return mappings


def cohort_audit(path, *, expected_rows=101766):
    audit_zip(path, expected_rows=expected_rows)
    dispositions, coded, unmeasured = Counter(), Counter(), Counter()
    groups = {p: set() for p in ('development', 'calibration', 'test')}
    counts, signatures = Counter(), defaultdict(set)
    community_rows = 0
    with zipfile.ZipFile(path) as archive:
        mappings = read_mapping(archive)
        with archive.open(member(archive, 'diabetic_data.csv')) as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as stream:
            for row in csv.DictReader(stream):
                for field, mapping in mappings.items():
                    if row[field] not in mapping:
                        raise ValueError('unmapped administrative code')
                    coded[field] += row[field] in MISSING_CODES[field]
                for field in ('A1Cresult', 'max_glu_serum'):
                    unmeasured[field] += row[field] == 'None'
                coded['gender'] += row['gender'] == 'Unknown/Invalid'
                status = classify_discharge(row['discharge_disposition_id'])
                dispositions[status] += 1
                if status not in ('community', 'other_live'):
                    continue
                community_rows += status == 'community'
                patient = row['patient_nbr']
                partition = group_partition(patient)
                groups[partition].add(patient)
                counts[partition] += 1
                signatures[tuple(feature_vector(row).values())].add(patient)
    overlap = sum(len(groups[a] & groups[b]) for a, b in (('development', 'calibration'), ('development', 'test'), ('calibration', 'test')))
    if overlap or sum(dispositions.values()) != expected_rows:
        raise ValueError('cohort denominator or patient grouping mismatch')
    return {'rows': expected_rows, 'disposition_categories': {k: suppress(dispositions[k]) for k in ('death', 'hospice', 'unknown', 'not_completed', 'community', 'other_live')},
            'candidate_eligible_rows': sum(counts.values()), 'community_only_rows': community_rows,
            'coded_missing': {k: suppress(v) for k, v in coded.items()},
            'laboratory_not_measured': {k: suppress(v) for k, v in unmeasured.items()},
            'candidate_partitions': {p: {'patients': len(ids), 'rows': counts[p]} for p, ids in groups.items()},
            'patient_group_overlap': overlap,
            'feature_signatures_shared_by_patients': suppress(sum(len(ids) > 1 for ids in signatures.values())),
            'feature_signatures_crossing_partitions': suppress(sum(len({group_partition(i) for i in ids}) > 1 for ids in signatures.values() if len(ids) > 1)),
            'admission_feature_allowlist': ADMISSION_FEATURES, 'discharge_feature_allowlist': DISCHARGE_FEATURES,
            'seed': SEED, 'eligibility_and_split_frozen': False, 'qualification': 'not_qualified', 'model_fit': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--official-archive', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    receipt = {'schema_version': '0.1.0', 'benchmark': 'B07', 'source': OFFICIAL,
               'status': 'failed', 'qualification': 'not_qualified', 'model_fit': False}
    try:
        receipt['official_integrity'] = verify_official(args.official_archive)
        receipt.update(cohort_audit(args.official_archive), status='candidate_cohort_audit_only')
    except Exception as exc:
        receipt['error_type'] = type(exc).__name__
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    if receipt['status'] == 'failed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
