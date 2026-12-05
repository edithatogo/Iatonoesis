"""Source-preserving B07 projection and limited RD27 OMOP interoperability audit."""
import argparse
import csv
import hashlib
import json
import io
import zipfile
import re
from collections import Counter
from datetime import date
from pathlib import Path

from .readmission_audit import LABELS, group_partition, suppress
from .readmission_cohort import classify_discharge, feature_vector
from .readmission_outcomes import candidate_targets

SOURCE = 'https://physionet.org/files/mimic-iv-demo-omop/0.9/'
TABLES = {
    'person': {'person_id'},
    'visit_occurrence': {'visit_occurrence_id', 'person_id', 'visit_start_date', 'visit_end_date'},
    'observation_period': {'observation_period_id', 'person_id', 'observation_period_start_date', 'observation_period_end_date'},
    'condition_occurrence': {'condition_occurrence_id', 'person_id', 'visit_occurrence_id', 'condition_concept_id'},
    'cdm_source': {'cdm_version'},
}
CAP = 8_000_000


def uci_projection(row):
    """Internal encounter projection, NOT a CDM row or a publication format."""
    for field in ('patient_nbr', 'encounter_id'):
        value = row[field]
        if not re.fullmatch(r'0|[1-9][0-9]*', value):
            raise ValueError('invalid source identifier')
    if row['readmitted'] not in LABELS:
        raise ValueError('invalid source readmission label')
    status = classify_discharge(row['discharge_disposition_id'])
    outcomes = candidate_targets(row)
    outcomes['recorded_readmission_lt30'] = int(row['readmitted'] == '<30') if status in ('community', 'other_live') else None
    return dict(source_id='B07', source_family='UCI diabetes', representation='omop_aligned_projection',
                cdm_conformant=False, person_key=['B07', row['patient_nbr']],
                encounter_key=['B07', row['encounter_id']], partition=group_partition(row['patient_nbr']),
                date_precision='none', visit_start_date=None, visit_end_date=None,
                diabetes_cohort='source_selected_diabetes', source_readmission_label=row['readmitted'],
                discharge_source_value=row['discharge_disposition_id'],
                diagnoses=[dict(position=k, source_value=None if row[k] in ('', '?') else row[k],
                                standard_concept_id=None) for k in ('diag_1', 'diag_2', 'diag_3')],
                admission_features=feature_vector(row, admission_only=True),
                discharge_features=feature_vector(row), outcomes=outcomes)


def aggregate_uci(rows):
    people, encounters = set(), set()
    eligible = Counter()
    missing_diagnoses = Counter()
    for row in rows:
        p = uci_projection(row)
        key = tuple(p['encounter_key'])
        if key in encounters:
            raise ValueError('duplicate encounter')
        encounters.add(key)
        people.add(tuple(p['person_key']))
        for name, label in p['outcomes'].items():
            eligible[name] += label is not None
        for diagnosis in p['diagnoses']:
            missing_diagnoses[diagnosis['position']] += diagnosis['source_value'] is None
    if not encounters:
        raise ValueError('empty projection')
    return dict(source='B07', source_family='UCI diabetes', status='projection_audit_completed',
                representation='omop_aligned_projection', cdm_conformant=False,
                rows=len(encounters), person_groups=len(people),
                eligible={k: suppress(v) for k, v in eligible.items()},
                missing_diagnosis_slots={k: suppress(v) for k, v in missing_diagnoses.items()},
                standard_concepts_mapped=0, dates_available=False, raw_records_in_receipt=False,
                clinical_fit=False, qualification='not_admitted')


def audit_uci(path):
    from .readmission_audit import audit_zip
    from .readmission_cohort import member, read_mapping, verify_official

    integrity = verify_official(path)
    structure = audit_zip(path)
    with zipfile.ZipFile(path) as archive:
        read_mapping(archive)
        with archive.open(member(archive, 'diabetic_data.csv')) as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as stream:
            result = aggregate_uci(csv.DictReader(stream, strict=True))
    if result['rows'] != structure['rows'] or result['person_groups'] != structure['patients']:
        raise ValueError('projection denominator mismatch')
    return dict(result, source_integrity=integrity)


def read_limited(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > CAP:
        raise ValueError('invalid or oversized file')
    return path.read_bytes()


def verify_tables(root):
    manifest = read_limited(root/'SHA256SUMS.txt')
    expected = {}
    needed = {'1_omop_data_csv/'+name+'.csv': name for name in TABLES}
    for line in manifest.decode('utf-8').splitlines():
        match = re.fullmatch(r'([0-9a-fA-F]{64})\s+\*?(.+)', line)
        if not match:
            continue
        name = needed.get(match[2].removeprefix('./'))
        if name is None:
            continue
        if name in expected:
            raise ValueError('duplicate checksum entry')
        expected[name] = match[1].lower()
    if set(expected) != set(TABLES):
        raise ValueError('incomplete publisher checksum manifest')
    result = {}
    for name, sha in expected.items():
        data = read_limited(root/(name+'.csv'))
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError('source integrity mismatch')
        result[name] = dict(bytes=len(data), sha256=sha)
    return hashlib.sha256(manifest).hexdigest(), result


def table_rows(path, required):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames is None or not required <= set(reader.fieldnames) or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError('unexpected table schema')
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError('invalid row width')
            yield row


def _date_checks(row, prefix):
    try:
        start, end = (date.fromisoformat(row[prefix+s+'_date']) for s in ('start', 'end'))
    except ValueError:
        return 'missing_or_invalid_date'
    return 'invalid_date_order' if end < start else 'valid_dates'


def audit_mimic(root, *, expected_people=100):
    checksum, verified = verify_tables(root)
    rows = {name: list(table_rows(root/(name+'.csv'), fields)) for name, fields in TABLES.items()}
    people = {r['person_id'] for r in rows['person']}
    if '' in people or len(people) != len(rows['person']) or len(people) != expected_people:
        raise ValueError('unexpected person count or key')
    versions = rows['cdm_source']
    if len(versions) != 1 or not re.fullmatch(r'[0-9]+(?:\.[0-9]+){1,2}', versions[0]['cdm_version']):
        raise ValueError('unrecognised CDM version metadata')
    visits = {r['visit_occurrence_id']: r['person_id'] for r in rows['visit_occurrence']}
    summary = {name: {'rows': suppress(len(table))} for name, table in rows.items()}
    for name in ('visit_occurrence', 'observation_period', 'condition_occurrence'):
        table = rows[name]
        ids = [r[name+'_id'] for r in table]
        counts = Counter(orphan_person=sum(r['person_id'] not in people for r in table),
                         missing_key=sum(not k for k in ids), duplicate_key=len(ids)-len(set(ids)))
        if name != 'condition_occurrence':
            dates = Counter(_date_checks(r, 'visit_' if name == 'visit_occurrence' else 'observation_period_') for r in table)
            counts.update({k: dates[k] for k in ('missing_or_invalid_date', 'invalid_date_order')})
        else:
            counts.update(orphan_visit=sum(bool(r['visit_occurrence_id']) and r['visit_occurrence_id'] not in visits for r in table),
                          visit_person_mismatch=sum(r['visit_occurrence_id'] in visits and visits[r['visit_occurrence_id']] != r['person_id'] for r in table),
                          zero_concept=sum(r['condition_concept_id'] in ('', '0') for r in table))
        summary[name].update({k: suppress(v) for k, v in counts.items()})
    return dict(source='RD27', source_family='MIMIC', source_version='0.9', publisher_manifest_sha256=checksum,
                verified_files=verified, cdm_version_reported=versions[0]['cdm_version'], person_count=len(people),
                tables=summary, cdm_conformance='not_established', scope='interoperability_smoke_only',
                status='structural_audit_completed', raw_records_in_receipt=False, clinical_fit=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', choices=('uci', 'mimic'))
    p.add_argument('path', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    try:
        result = audit_mimic(args.path) if args.source == 'mimic' else audit_uci(args.path)
    except (OSError, ValueError, csv.Error) as exc:
        result = dict(source='RD27' if args.source == 'mimic' else 'B07', status='failed', error_type=type(exc).__name__,
                      cdm_conformance='not_established', clinical_fit=False)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    if result['status'] == 'failed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
