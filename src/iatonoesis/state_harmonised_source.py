"""Verified public source bytes and fixed-cutoff hourly HR medians, in memory only."""
import csv
import io
import tarfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from urllib.parse import quote

from . import physionet_audit as p19, physionet2012 as p12
from . import physionet2012_grouped as grouped

HORIZONS = (1, 3, 6)
PREVIOUS_PER_COHORT = 128
NEW_PER_COHORT = 256
INVENTORY_COUNTS = {'A': 20336, 'B': 20000}
INVENTORY_SHA256 = {
    'A': 'dfb29db1499c359a8fcdd4fedf9fe6d1942c57f2ef4f93cf5a469940758a3433',
    'B': 'c52f3eb06ee68b8859d47aee485803b0ecfce773a8e5b38e64621cc7f3b58c9a'}
PREVIOUS_MANIFEST = 'bd1255b21e0a7dcf8be66d469c5057fc91d1520d8eb5c2552d6deefd8d68c9ee'
REPLICATION_MANIFEST = '5b6073d8241353b1f56e431b05c68fc544b15b9da2cb9c9ce5ac41686dc7426f'
ARCHIVE_RECORDS = 4000
ARCHIVE_SHA256 = {
    'A': '8cb250f179cd0952b4b9ebcf8954b63d70383131670fac1cfee13deaa13ca920',
    'B': 'b1637a2a423a8e76f8f087896cfc5fdf28f88519e1f4e874fbda69b2a64dac30'}
GROUPED_MANIFEST = '7b145302046c277d4d814e2ad7187d10fc377c2ec2ac844e74cb62c53286c7da'
GROUPED_COUNTS = {
    'A': dict(records=4000, retained=3999,
              partitions={'development': 3212, 'calibration': 787, 'quarantine': 1},
              eligible_observed_targets={'1': 3643, '3': 3644, '6': 3656},
              archive_sha256=ARCHIVE_SHA256['A']),
    'B': dict(records=4000, retained=3999, partitions={'test': 3999, 'quarantine': 1},
              eligible_observed_targets={'1': 3665, '3': 3661, '6': 3643},
              archive_sha256=ARCHIVE_SHA256['B'])}


def project_2019(raw):
    """Use actual ICU-hour indices; never move cutoff to an observed future value."""
    try:
        p19.inspect_record(raw)
        time, hr = (p19.HEADER.index(k) for k in ('ICULOS', 'HR'))
        values = {}
        for line in raw.decode('ascii').splitlines()[1:]:
            row = line.split('|')
            values[int(float(row[time]))] = None if row[hr] == 'NaN' else float(row[hr])
        history = [values.get(i) for i in range(1, 7)]
        targets = {str(h): values[6 + h] for h in HORIZONS if values.get(6 + h) is not None}
        return dict(history=history, targets=targets if any(v is not None for v in history) else {})
    except Exception:
        raise ValueError('2019 projection invalid') from None


def project_2012(raw, identifier):
    """Median of all valid HR values within each half-open admission-hour bin."""
    try:
        p12.parse(raw, identifier)  # Preserve the established schema and identity validation.
        bins = defaultdict(list)
        for time, parameter, value in list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))[1:]:
            if parameter == 'HR' and float(value) != -1:
                hour, minute = map(int, time.split(':'))
                bins[(hour * 60 + minute) // 60].append(float(value))
        history = [median(bins[i]) if bins[i] else None for i in range(6)]
        targets = {str(h): median(bins[5 + h]) for h in HORIZONS if bins[5 + h]}
        return dict(history=history, targets=targets if any(v is not None for v in history) else {})
    except Exception:
        raise ValueError('2012 projection invalid') from None


def _census(rows):
    return dict(
        split_counts=dict(Counter(row['split'] for row in rows)),
        history_available_counts=dict(Counter(row['split'] for row in rows
                                              if any(v is not None for v in row['history']))),
        eligible_counts={str(h): dict(Counter(row['split'] for row in rows
                                             if str(h) in row['targets'])) for h in HORIZONS},
        projected_rows_sha256=p12.digest(rows))


def _freeze_2019(inventories, fetch):
    if (set(inventories) != {'A', 'B'}
            or {c: len(v) for c, v in inventories.items()} != INVENTORY_COUNTS
            or {c: p19.canonical(sorted(v)) for c, v in inventories.items()} != INVENTORY_SHA256
            or set(inventories['A']) & set(inventories['B'])):
        raise ValueError('2019 inventory mismatch')
    rows, previous, replication, seen = [], [], [], set()
    for cohort in ('A', 'B'):
        keys = p19.sample_keys(inventories[cohort], PREVIOUS_PER_COHORT + NEW_PER_COHORT)
        def examine(key):
            try:
                raw = fetch(cohort, key)
                return p19.sha(raw), len(raw), project_2019(raw)
            except Exception:
                raise ValueError('2019 retrieval or validation failed') from None
        with ThreadPoolExecutor(max_workers=8) as pool:
            for position, (key, (sha, size, projection)) in enumerate(zip(keys, pool.map(examine, keys))):
                if sha in seen:
                    raise ValueError('2019 duplicate source content')
                seen.add(sha)
                split = p19.partition(cohort, key)
                receipt = (cohort, key, sha, size, split)
                if position < PREVIOUS_PER_COHORT:
                    previous.append(receipt)
                else:
                    replication.append(receipt)
                    rows.append(dict(id=p19.sha((p19.SEED + '|' + cohort + '|' + key).encode()),
                                     split=split, **projection))
    if p19.canonical(previous) != PREVIOUS_MANIFEST:
        raise ValueError('2019 previous sample manifest mismatch')
    if p19.canonical(replication) != REPLICATION_MANIFEST:
        raise ValueError('2019 replication manifest mismatch')
    provenance = dict(
        source='https://physionet.org/content/challenge-2019/1.0.0/', licence='CC-BY-4.0',
        source_manifest_sha256=REPLICATION_MANIFEST, previous_source_manifest_sha256=PREVIOUS_MANIFEST,
        inventory_sha256=INVENTORY_SHA256, sampled_records=len(rows),
        duplicate_audit=dict(previous_records=len(previous), new_records=len(replication),
                             compared_records=len(seen), exact_duplicates=0, cross_sample_exact_duplicates=0),
        reference='publisher hourly HR medians; ICU hours 1..6 history and 7/9/12 targets',
        **_census(rows))
    return dict(rows=rows, provenance=provenance)


def _freeze_2012(archives):
    if set(archives) != {'A', 'B'} or any(p12.sha(blob) != ARCHIVE_SHA256[c] for c, blob in archives.items()):
        raise ValueError('2012 archive hash mismatch')
    try:
        frozen = grouped.freeze_grouped(archives, expected=ARCHIVE_RECORDS)
    except Exception:
        raise ValueError('2012 grouped source validation failed') from None
    if (frozen['manifest_sha256'] != GROUPED_MANIFEST
            or frozen['audit']['quarantined_records'] != 2
            or frozen['audit']['cross_cohort_components'] != 1
            or frozen['audit']['quarantined_by_cohort'] != {'A': 1, 'B': 1}):
        raise ValueError('2012 source manifest or quarantine mismatch')
    if frozen['counts'] != GROUPED_COUNTS:
        raise ValueError('2012 source counts mismatch')
    retained = {row['id']: row for row in frozen['rows']}
    expected_splits = Counter()
    for count in GROUPED_COUNTS.values():
        expected_splits.update({k: n for k, n in count['partitions'].items() if k != 'quarantine'})
    if len(retained) != len(frozen['rows']) or Counter(row['split'] for row in retained.values()) != expected_splits:
        raise ValueError('2012 retained partitions mismatch')
    projections = {}
    # Archives have been fully validated by freeze_grouped/unpack before this second in-memory pass.
    for blob in archives.values():
        with tarfile.open(fileobj=io.BytesIO(blob), mode='r:gz') as archive:
            for entry in archive:
                if not entry.isfile():
                    continue
                identifier = entry.name.rsplit('/', 1)[-1].removesuffix('.txt')
                ident = p12.sha((p12.SEED + '|' + identifier).encode())
                if ident not in retained:
                    continue
                if ident in projections:
                    raise ValueError('2012 projection identity mismatch')
                source = archive.extractfile(entry)
                if source is None:
                    raise ValueError('2012 projection member unreadable')
                projections[ident] = project_2012(source.read(entry.size + 1), identifier)
    if set(projections) != set(retained):
        raise ValueError('2012 projection identity mismatch')
    rows = []
    for original in frozen['rows']:
        projection = projections[original['id']]
        if (set(projection['targets']) != set(original['targets'])
                or [x is None for x in projection['history']] != [x is None for x in original['history']]):
            raise ValueError('2012 median projection eligibility mismatch')
        rows.append(dict(id=original['id'], split=original['split'], **projection))
    provenance = dict(
        source='https://physionet.org/content/challenge-2012/1.0.0/', licence='ODC-By-1.0',
        source_manifest_sha256=GROUPED_MANIFEST, archive_sha256=ARCHIVE_SHA256,
        source_counts=frozen['counts'], duplicate_audit=frozen['audit'], retained_records=len(rows),
        reference='hourly HR medians; admission minutes [0,360) history and [360,420)/[480,540)/[660,720) targets',
        **_census(rows))
    return dict(rows=rows, provenance=provenance)


def freeze_sources():
    """Acquire only the pinned public sources; return records to authorised execution memory."""
    try:
        inventories = {c: p19.inventory(c) for c in ('A', 'B')}
    except Exception:
        raise ValueError('2019 source acquisition failed') from None
    source_2019 = _freeze_2019(inventories, lambda c, k: p19.get(
        p19.SOURCE + quote(p19.PREFIX + c + '/' + k, safe='/'), 2_000_000))
    try:
        archives = {c: p12.acquire(c) for c in ('A', 'B')}
    except Exception:
        raise ValueError('2012 source acquisition failed') from None
    return {'2019': source_2019, '2012': _freeze_2012(archives)}
