"""Synthetic exact-match lineage fixture; not source acquisition or data admission."""
import re
from collections import defaultdict

from .run_contracts import canonical_sha256

CONFIGS = ('pqa_labeled', 'pqa_artificial')
KEYS = ('pubid', 'question_sha256', 'context_sha256')
MATCH_KEYS = ('config', 'question_sha256', 'context_sha256')


def _pubid(value):
    return type(value) is int and 0 < value <= 2147483647


def _hash(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def _metadata(row, id_key):
    if type(row) is not dict or set(row) != {*MATCH_KEYS, id_key}:
        raise ValueError('unexpected metadata fields')
    if row['config'] not in CONFIGS or not all(_hash(row[k]) for k in MATCH_KEYS[1:]):
        raise ValueError('invalid metadata identity')
    identity = row[id_key]
    if id_key == 'pubid':
        valid = _pubid(identity)
    else:
        valid = isinstance(identity, str) and re.fullmatch(r'[A-Za-z0-9_.:-]{1,96}', identity)
    if not valid:
        raise ValueError('invalid row identity')
    return tuple(row[k] for k in MATCH_KEYS)


def match_lineage(rows, sources, *, data_class, exposed_pubids):
    """Resolve exact question/ordered-context digests, within declared source config.

    Return group keys for the existing run-contract validator. Unknown and
    ambiguous matches and declared exposure are held; match is not independence.
    Synthetic fixture only, no raw text or answer labels accepted.
    """
    if data_class != 'synthetic':
        raise ValueError('synthetic metadata only')
    if not all(isinstance(x, (list, tuple)) and 1 <= len(x) <= 20000 for x in (rows, sources)):
        raise ValueError('bounded nonempty metadata required')
    if not isinstance(exposed_pubids, (list, tuple)) or not all(_pubid(x) for x in exposed_pubids):
        raise ValueError('explicit exposure metadata required')
    exposed = set(exposed_pubids)
    index = defaultdict(set)
    for r in sources:
        index[_metadata(r, 'pubid')].add(r['pubid'])
    counts = dict(matched=0, ambiguous=0, unmatched=0, previously_exposed=0)
    seen = set()
    out = []
    for r in rows:
        key = _metadata(r, 'row_id')
        row_id = r['row_id']
        if row_id in seen:
            raise ValueError('duplicate candidate row identity')
        seen.add(row_id)
        possible = index.get(key, set())
        groups = None
        if not possible:
            status = 'unmatched'
        elif len(possible) != 1:
            status = 'ambiguous'
        elif next(iter(possible)) in exposed:
            status = 'previously_exposed'
        else:
            status = 'matched'
            groups = dict(pubid=str(next(iter(possible))), question_sha256=key[1], context_sha256=key[2])
        counts[status] += 1
        out.append(dict(row_id=row_id, status=status, groups=groups))
    out.sort(key=lambda r: r['row_id'])
    return dict(scope='synthetic_lineage_fixture', confirmatory_eligible=False,
                counts=counts, grouping_keys=list(KEYS), rows=out,
                assignment_sha256=canonical_sha256(out))
