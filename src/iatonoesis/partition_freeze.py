"""Synthetic-only partition receipt; extends, not replaces, common run contracts."""

from datetime import date

from .run_contracts import canonical_sha256, validate_dataset

PARTITIONS = ('development', 'calibration', 'test')


def audit_freeze(data, inputs, references, ledger):
    """Bind synthetic partition, payloads and rights assertions; never certify independence."""
    if data.get('kind') != 'synthetic':
        raise ValueError('synthetic inputs only')
    validate_dataset(data)
    if ledger.get('scope') != 'synthetic_software_only':
        raise ValueError('invalid ledger scope')
    if ledger.get('exposure') != 'published_fixture_not_confirmatory':
        raise ValueError('invalid exposure declaration')
    origin = ledger.get('reference_origin')
    if not isinstance(origin, str) or not origin.strip():
        raise ValueError('missing reference origin')
    if ledger.get('rights') != data['rights']:
        raise ValueError('rights ledger mismatch')
    expected = (data['dataset_id'], data['revision'], data['sha256'], data['reference']['sha256'])
    actual = tuple(ledger.get(k) for k in ('dataset_id', 'revision', 'data_sha256', 'reference_sha256'))
    if actual != expected:
        raise ValueError('ledger identity mismatch')
    if canonical_sha256(inputs) != data['sha256']:
        raise ValueError('input hash mismatch')
    if canonical_sha256(references) != data['reference']['sha256']:
        raise ValueError('reference hash mismatch')
    ids = {row['id'] for row in data['rows']}
    if not isinstance(inputs, dict) or not isinstance(references, dict) or set(inputs) != ids or set(references) != ids:
        raise ValueError('input/reference case IDs mismatch')
    groups = ledger.get('required_groups')
    if groups != data['grouping_keys']:
        raise ValueError('required group mismatch')
    temporal = ledger.get('temporal_order')
    if type(temporal) is not bool:
        raise ValueError('explicit temporal policy required')
    counts = {part: 0 for part in PARTITIONS}
    dates = {part: [] for part in PARTITIONS}
    for row in data['rows']:
        part = row['split']
        counts[part] += 1
        if temporal:
            value = row.get('date')
            try:
                parsed = date.fromisoformat(value)
                if parsed.isoformat() != value:
                    raise ValueError('noncanonical date')
            except (TypeError, ValueError) as exc:
                raise ValueError('invalid partition date') from exc
            dates[part].append(parsed)
    if temporal and any(max(dates[a]) >= min(dates[b]) for a, b in zip(PARTITIONS, PARTITIONS[1:])):
        raise ValueError('temporal overlap between partitions')
    return dict(manifest_sha256=canonical_sha256(data), ledger_sha256=canonical_sha256(ledger),
                partition_counts=counts, temporal_order_verified=temporal,
                confirmatory_eligible=False, scope='synthetic_software_only')
