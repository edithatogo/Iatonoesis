"""Authored source fixtures: no network calls or public records in tests."""
import io
import json
import tarfile
from copy import deepcopy
from collections import Counter

import pytest

from iatonoesis import state_harmonised_source as s
from iatonoesis import physionet_audit as p19
from iatonoesis import physionet2012 as p12
from iatonoesis import physionet2012_grouped as grouped


def psv(values):
    lines = ['|'.join(p19.HEADER)]
    for hour, value in sorted(values.items()):
        row = ['NaN'] * len(p19.HEADER)
        for name, item in {'HR': value, 'ICULOS': hour, 'SepsisLabel': 0}.items():
            row[p19.HEADER.index(name)] = 'NaN' if item is None else str(item)
        lines.append('|'.join(row))
    return ('\n'.join(lines) + '\n').encode()


def csv_record(identifier, values):
    rows = ['Time,Parameter,Value', '00:00,RecordID,' + identifier]
    rows += [f'{minute // 60:02}:{minute % 60:02},HR,{value}' for minute, value in values]
    return ('\n'.join(rows) + '\n').encode()


def tar(records, cohort):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode='w:gz') as archive:
        directory = tarfile.TarInfo('set-' + cohort.lower())
        directory.type = tarfile.DIRTYPE
        archive.addfile(directory)
        for key, raw in records:
            entry = tarfile.TarInfo('set-' + cohort.lower() + '/' + key + '.txt')
            entry.size = len(raw)
            archive.addfile(entry, io.BytesIO(raw))
    return stream.getvalue()


def test_fixed_2019_bins_and_no_future_eligibility_fallback():
    values = {1: 10, 2: None, 4: 40, 6: 60, 7: 70, 8: 800, 9: 90, 12: 120, 13: 1300}
    projected = s.project_2019(psv(values))
    assert projected == {'history': [10., None, None, 40., None, 60.],
                         'targets': {'1': 70., '3': 90., '6': 120.}}
    values[7] = None
    assert s.project_2019(psv(values))['targets'] == {'3': 90., '6': 120.}
    assert s.project_2019(psv({7: 70, 8: 80, 9: 90, 12: 120})) == {
        'history': [None] * 6, 'targets': {}}
    assert s.project_2019(psv({1: 10, 6: 60}))['targets'] == {}
    values[13] = 9999
    assert s.project_2019(psv(values))['history'] == projected['history']


def test_2012_medians_and_every_target_boundary():
    values = [(0, 40), (10, 90), (59, 60), (60, 70), (359, 80),
              (360, 100), (370, 50), (419, 60), (420, 900), (479, 900),
              (480, 100), (500, 40), (539, 80), (540, 900), (659, 900),
              (660, 90), (680, 30), (719, 70), (720, 900), (30, -1)]
    projected = s.project_2012(csv_record('100001', values), '100001')
    assert projected == {'history': [60., 70., None, None, None, 80.],
                         'targets': {'1': 60., '3': 80., '6': 70.}}
    assert s.project_2012(csv_record('100001', [(0, 10), (20, 20), (360, 0)]), '100001') == {
        'history': [15., None, None, None, None, None], 'targets': {'1': 0.}}
    assert s.project_2012(csv_record('100001', [(360, 70)]), '100001') == {
        'history': [None] * 6, 'targets': {}}


@pytest.mark.parametrize('raw,identifier', [(b'private-invalid-source', '100001'),
    (csv_record('100002', [(0, 70)]), '100001'),
    (csv_record('100001', [(0, 'nan')]), '100001')])
def test_projection_errors_are_static(raw, identifier):
    with pytest.raises(ValueError, match='^2012 projection invalid$'):
        s.project_2012(raw, identifier)
    with pytest.raises(ValueError, match='^2019 projection invalid$'):
        s.project_2019(raw)


def setup_2019(monkeypatch):
    inventories = {'A': [f'p{i:06}.psv' for i in range(8)],
                   'B': [f'p{i:06}.psv' for i in range(100, 108)]}
    monkeypatch.setattr(s, 'PREVIOUS_PER_COHORT', 2)
    monkeypatch.setattr(s, 'NEW_PER_COHORT', 3)
    monkeypatch.setattr(s, 'INVENTORY_COUNTS', {c: len(v) for c, v in inventories.items()})
    monkeypatch.setattr(s, 'INVENTORY_SHA256', {c: p19.canonical(sorted(v)) for c, v in inventories.items()})
    records = {(c, k): psv({1: int(k[1:7]) + 10, 7: int(k[1:7]) + 20})
               for c, keys in inventories.items() for k in keys}
    no_history = p19.sample_keys(inventories['A'], 5)[2]
    records['A', no_history] = psv({7: 700})
    manifests = {'previous': [], 'new': []}
    for c in ('A', 'B'):
        for i, k in enumerate(p19.sample_keys(inventories[c], 5)):
            raw = records[c, k]
            manifests['previous' if i < 2 else 'new'].append((c, k, p19.sha(raw), len(raw), p19.partition(c, k)))
    monkeypatch.setattr(s, 'PREVIOUS_MANIFEST', p19.canonical(manifests['previous']))
    monkeypatch.setattr(s, 'REPLICATION_MANIFEST', p19.canonical(manifests['new']))
    return inventories, records


def test_2019_freeze_verifies_both_samples_and_keeps_unobserved_rows(monkeypatch):
    inventories, records = setup_2019(monkeypatch)
    out = s._freeze_2019(inventories, lambda c, k: records[c, k])
    assert len(out['rows']) == 6
    assert sum(not row['targets'] for row in out['rows']) == 1
    assert out['provenance']['duplicate_audit']['compared_records'] == 10
    assert out['provenance']['duplicate_audit']['cross_sample_exact_duplicates'] == 0
    assert out['provenance']['source_manifest_sha256'] == s.REPLICATION_MANIFEST
    assert out['provenance']['previous_source_manifest_sha256'] == s.PREVIOUS_MANIFEST
    assert len(out['provenance']['projected_rows_sha256']) == 64
    assert 'p000' not in json.dumps(out['provenance'])
    assert out == s._freeze_2019({c: list(reversed(keys)) for c, keys in inventories.items()},
                                lambda c, k: records[c, k])
    monkeypatch.setattr(s, 'PREVIOUS_MANIFEST', '0' * 64)
    with pytest.raises(ValueError, match='2019 previous sample manifest mismatch'):
        s._freeze_2019(inventories, lambda c, k: records[c, k])


def test_2019_inventory_content_and_manifest_fail_closed(monkeypatch):
    inventories, records = setup_2019(monkeypatch)
    changed = dict(inventories, A=inventories['A'][:-1])
    with pytest.raises(ValueError, match='2019 inventory mismatch'):
        s._freeze_2019(changed, lambda c, k: records[c, k])
    selected = p19.sample_keys(inventories['A'], 5)
    duplicate = dict(records)
    duplicate['A', selected[2]] = records['A', selected[0]]
    with pytest.raises(ValueError, match='2019 duplicate source content'):
        s._freeze_2019(inventories, lambda c, k: duplicate[c, k])
    monkeypatch.setattr(s, 'REPLICATION_MANIFEST', '0' * 64)
    with pytest.raises(ValueError, match='2019 replication manifest mismatch'):
        s._freeze_2019(inventories, lambda c, k: records[c, k])
    def failed_fetch(*_):
        raise RuntimeError('sensitive record identifier')
    with pytest.raises(ValueError, match='^2019 retrieval or validation failed$'):
        s._freeze_2019(inventories, failed_fetch)


def setup_2012(monkeypatch):
    archives = {c: tar([(str(start + i), csv_record(str(start + i),
                    [(0, 70 + (i if i < 2 else 99)), (20, 80 + (i if i < 2 else 99)),
                     (40, 90 + (i if i < 2 else 99)), (360, 85 + (i if i < 2 else 99))]))
                    for i in range(3)], c) for c, start in [('A', 100001), ('B', 200001)]}
    # Leave only the final cross-cohort duplicate pair; other B records differ.
    archives['B'] = tar([(str(200001 + i), csv_record(str(200001 + i),
                    [(0, 70 + (i + 5 if i < 2 else 99)), (20, 80 + (i + 5 if i < 2 else 99)),
                     (40, 90 + (i + 5 if i < 2 else 99)), (360, 85 + (i + 5 if i < 2 else 99))]))
                    for i in range(3)], 'B')
    original = grouped.freeze_grouped(archives, expected=3)
    monkeypatch.setattr(s, 'ARCHIVE_SHA256', {c: p12.sha(blob) for c, blob in archives.items()})
    monkeypatch.setattr(s, 'GROUPED_MANIFEST', original['manifest_sha256'])
    monkeypatch.setattr(s, 'GROUPED_COUNTS', original['counts'])
    monkeypatch.setattr(s, 'ARCHIVE_RECORDS', 3)
    return archives, original


def test_2012_verified_quarantine_join_and_median_projection(monkeypatch):
    archives, original = setup_2012(monkeypatch)
    out = s._freeze_2012(archives)
    assert len(out['rows']) == 4
    assert {r['id'] for r in out['rows']} == {r['id'] for r in original['rows']}
    assert all(r['history'][0] != old['history'][0] for r, old in zip(out['rows'], original['rows']))
    assert out['provenance']['duplicate_audit']['quarantined_records'] == 2
    assert out['provenance']['split_counts'] == dict(Counter(r['split'] for r in original['rows']))
    assert '100001' not in json.dumps(out['provenance'])
    assert 'history' not in out['provenance'] and 'targets' not in out['provenance']
    with pytest.raises(ValueError, match='2012 archive hash mismatch'):
        s._freeze_2012(dict(archives, A=b'changed'))
    monkeypatch.setattr(s, 'GROUPED_MANIFEST', '0' * 64)
    with pytest.raises(ValueError, match='2012 source manifest or quarantine mismatch'):
        s._freeze_2012(archives)


def test_2012_quarantine_and_count_failures(monkeypatch):
    archives, original = setup_2012(monkeypatch)
    monkeypatch.setattr(s.grouped, 'freeze_grouped', lambda *_args, **_kwargs: original)
    original['audit']['quarantined_records'] = 0
    with pytest.raises(ValueError, match='2012 source manifest or quarantine mismatch'):
        s._freeze_2012(archives)
    original['audit']['quarantined_records'] = 2
    monkeypatch.setattr(s, 'GROUPED_COUNTS', {})
    with pytest.raises(ValueError, match='2012 source counts mismatch'):
        s._freeze_2012(archives)


def test_retained_subjects_and_projection_eligibility_cannot_change(monkeypatch):
    archives, original = setup_2012(monkeypatch)
    altered = deepcopy(original)
    altered['rows'][0]['split'] = 'test'
    monkeypatch.setattr(s.grouped, 'freeze_grouped', lambda *_args, **_kwargs: altered)
    with pytest.raises(ValueError, match='2012 retained partitions mismatch'):
        s._freeze_2012(archives)
    altered = deepcopy(original)
    altered['rows'][0]['id'] = 'f' * 64
    with pytest.raises(ValueError, match='2012 projection identity mismatch'):
        s._freeze_2012(archives)
    altered = deepcopy(original)
    altered['rows'][0]['targets'] = {}
    with pytest.raises(ValueError, match='2012 median projection eligibility mismatch'):
        s._freeze_2012(archives)
    def broken_group(*_args, **_kwargs):
        raise RuntimeError('private source content')
    monkeypatch.setattr(s.grouped, 'freeze_grouped', broken_group)
    with pytest.raises(ValueError, match='^2012 grouped source validation failed$'):
        s._freeze_2012(archives)


def test_freeze_sources_production_paths_have_static_errors_and_no_outputs(monkeypatch, capsys):
    inventories, records = setup_2019(monkeypatch)
    archives, _ = setup_2012(monkeypatch)
    monkeypatch.setattr(s.p19, 'inventory', inventories.__getitem__)
    def fetch(url, limit):
        assert limit == 2_000_000
        for (cohort, key), raw in records.items():
            if url.endswith(p19.PREFIX + cohort + '/' + key):
                return raw
        raise AssertionError('unexpected source URL')
    monkeypatch.setattr(s.p19, 'get', fetch)
    monkeypatch.setattr(s.p12, 'acquire', archives.__getitem__)
    result = s.freeze_sources()
    assert set(result) == {'2019', '2012'}
    assert len(result['2019']['rows']) == 6 and len(result['2012']['rows']) == 4
    assert capsys.readouterr() == ('', '')
    def blocked(_):
        raise RuntimeError('source identity or sensitive value')
    monkeypatch.setattr(s.p12, 'acquire', blocked)
    with pytest.raises(ValueError, match='^2012 source acquisition failed$'):
        s.freeze_sources()
    monkeypatch.setattr(s.p19, 'inventory', blocked)
    with pytest.raises(ValueError, match='^2019 source acquisition failed$'):
        s.freeze_sources()
