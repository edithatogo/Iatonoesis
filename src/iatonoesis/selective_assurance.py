"""Synthetic binary decision assurance with frozen calibration and complete attempts."""
import math
import random
import re
from collections import defaultdict

from .metric_extensions import calibration
from .run_contracts import canonical_sha256

STATUSES = ('scored', 'abstained', 'unavailable', 'invalid', 'failed', 'held')
FIELDS = {'id', 'split', 'group', 'site', 'target', 'probability', 'status'}


def _number(x):
    return type(x) in (int, float) and math.isfinite(x)


def _digest(x):
    return isinstance(x, str) and re.fullmatch(r'[0-9a-f]{64}', x) is not None


def _identifier(x):
    return isinstance(x, str) and re.fullmatch(r'[A-Za-z0-9_.:-]{1,96}', x) is not None


def _rows(rows, partition):
    if not isinstance(rows, (list, tuple)) or not 1 <= len(rows) <= 2000:
        raise ValueError('bounded nonempty rows required')
    seen = set()
    for r in rows:
        if type(r) is not dict or set(r) != FIELDS:
            raise ValueError('invalid row fields')
        if r['split'] != partition:
            raise ValueError('wrong partition')
        if not all(_identifier(r[k]) for k in ('id', 'group', 'site')):
            raise ValueError('invalid synthetic identifier')
        if r['id'] in seen:
            raise ValueError('duplicate row ID')
        seen.add(r['id'])
        if type(r['target']) is not int or r['target'] not in (0, 1):
            raise ValueError('invalid binary target')
        if r['status'] not in STATUSES:
            raise ValueError('invalid attempt status')
        p = r['probability']
        if r['status'] == 'scored':
            if not _number(p) or not 0 <= p <= 1:
                raise ValueError('invalid probability')
        elif p is not None:
            raise ValueError('non-scored row must not contain a probability')
    return sorted(rows, key=lambda r: r['id'])


def _config(tuple_sha256, temperatures, thresholds, bins, seed, draws, site_disjoint):
    if not _digest(tuple_sha256):
        raise ValueError('invalid tuple digest')
    for values, lo, hi in ((temperatures, .1, 10), (thresholds, .5, 1)):
        if (not isinstance(values, (list, tuple)) or not 1 <= len(values) <= 20
                or not all(_number(x) and lo <= x <= hi for x in values)
                or list(values) != sorted(set(values))):
            raise ValueError('invalid prespecified grid')
    if (type(bins) is not int or not 1 <= bins <= 20 or type(seed) is not int
            or type(draws) is not int or not 1 <= draws <= 1000 or type(site_disjoint) is not bool):
        raise ValueError('invalid evaluation configuration')


def _scale(p, temperature):
    if p in (0, 1) or temperature == 1:
        return p
    x = (math.log(p) - math.log1p(-p)) / temperature
    return 1 / (1 + math.exp(-x)) if x >= 0 else math.exp(x) / (1 + math.exp(x))


def _loss(rows, temperature):
    values = [_scale(r['probability'], temperature) for r in rows]
    return -sum(math.log(max(1e-15, p if r['target'] else 1-p))
                for r, p in zip(rows, values)) / len(rows)


def _status_counts(rows):
    return {s: sum(r['status'] == s for r in rows) for s in STATUSES}


def freeze_calibration(rows, *, tuple_sha256, temperatures, thresholds, bins, seed, draws,
                       site_disjoint, data_class):
    """Fit a prespecified temperature grid on calibration rows only; freeze no live threshold."""
    if data_class != 'synthetic':
        raise ValueError('synthetic inputs only')
    _config(tuple_sha256, temperatures, thresholds, bins, seed, draws, site_disjoint)
    rows = _rows(rows, 'calibration')
    scored = [r for r in rows if r['status'] == 'scored']
    if {r['target'] for r in scored} != {0, 1}:
        raise ValueError('calibration needs both classes')
    if len({r['group'] for r in scored}) < 2:
        raise ValueError('calibration needs two groups')
    losses = [_loss(scored, t) for t in temperatures]
    best = min(range(len(losses)), key=lambda i: (losses[i], abs(temperatures[i]-1), temperatures[i]))
    return dict(schema_version='0.1.0', scope='synthetic_binary_assurance', tuple_sha256=tuple_sha256,
                calibration_sha256=canonical_sha256(rows), calibration_counts=_status_counts(rows),
                calibration_ids=sorted(r['id'] for r in rows),
                calibration_groups=sorted({r['group'] for r in rows}),
                calibration_sites=sorted({r['site'] for r in rows}),
                temperatures=list(temperatures), temperature=temperatures[best], losses=losses,
                thresholds=list(thresholds), bins=bins, seed=seed, draws=draws,
                site_disjoint=site_disjoint)


def _reliability(rows, probabilities, bins):
    labels = [r['target'] for r in rows if r['status'] == 'scored']
    p = [v for v in probabilities if v is not None]
    if not labels:
        return None
    # Positive/negative event reliability use all scored rows, including exact ties.
    return dict(positive=calibration(labels, p, bins=bins),
                negative=calibration([1-y for y in labels], [1-v for v in p], bins=bins))


def _counts(rows, probabilities, threshold):
    accepted = errors = severe_false = severe_total = 0
    for r, p in zip(rows, probabilities):
        severe_total += r['target']
        if p is not None and p != .5 and max(p, 1-p) >= threshold:
            accepted += 1
            prediction = int(p > .5)
            errors += prediction != r['target']
            severe_false += r['target'] == 1 and prediction == 0
    return (len(rows), accepted, errors, severe_total, severe_false)


def _rates(counts):
    n, a, e, s, f = counts
    return dict(coverage=a/n, risk=e/a if a else None, severe_false_accept_rate=f/s if s else None)


def _point(counts, threshold):
    n, a, e, s, f = counts
    return dict(threshold=threshold, attempted=n, accepted=a, errors=e, severe_total=s,
                severe_false_accepts=f, **_rates(counts))


def _strata(rows, probabilities, key):
    strata = defaultdict(list)
    for r, p in zip(rows, probabilities):
        strata[r[key]].append((r, p))
    return {k: ([r for r, _ in v], [p for _, p in v]) for k, v in sorted(strata.items())}


def _intervals(group_counts, *, seed, draws):
    values = {k: [] for k in ('coverage', 'risk', 'severe_false_accept_rate')}
    n = len(group_counts)
    if n >= 2:
        rng = random.Random(seed)
        for _ in range(draws):
            sample = [rng.choice(group_counts) for _ in range(n)]
            rates = _rates(tuple(map(sum, zip(*sample))))
            for key, value in rates.items():
                if value is not None:
                    values[key].append(value)
    result = {}
    for key, v in values.items():
        v.sort()
        supported = n >= 2 and len(v) >= math.ceil(.95*draws)
        result[key] = dict(groups=n, draws=draws, valid_draws=len(v),
                           lower=v[int(.025*(len(v)-1))] if supported else None,
                           upper=v[math.ceil(.975*(len(v)-1))] if supported else None)
    return result


def evaluate_frozen(rows, policy, *, expected_sha256, tuple_sha256, data_class):
    """Evaluate a separately pinned synthetic policy, never fit or select on test."""
    if data_class != 'synthetic':
        raise ValueError('synthetic inputs only')
    if not _digest(expected_sha256) or canonical_sha256(policy) != expected_sha256:
        raise ValueError('policy digest mismatch')
    if policy.get('schema_version') != '0.1.0' or policy.get('scope') != 'synthetic_binary_assurance':
        raise ValueError('invalid policy scope or version')
    if tuple_sha256 != policy['tuple_sha256']:
        raise ValueError('tuple mismatch')
    _config(tuple_sha256, policy['temperatures'], policy['thresholds'], policy['bins'],
            policy['seed'], policy['draws'], policy['site_disjoint'])
    if policy['temperature'] not in policy['temperatures']:
        raise ValueError('invalid frozen temperature')
    rows = _rows(rows, 'test')
    for key, field in (('id', 'calibration_ids'), ('group', 'calibration_groups'), ('site', 'calibration_sites')):
        if key == 'site' and not policy['site_disjoint']:
            continue
        if {r[key] for r in rows} & set(policy[field]):
            raise ValueError(f'{key.upper() if key == "id" else key} overlap')
    raw = [r['probability'] for r in rows]
    scaled = [_scale(p, policy['temperature']) if p is not None else None for p in raw]
    groups = _strata(rows, scaled, 'group')
    sites = _strata(rows, scaled, 'site')
    thresholds = policy['thresholds']
    curve = []
    for threshold in thresholds:
        p = _point(_counts(rows, scaled, threshold), threshold)
        p['intervals'] = _intervals([_counts(*g, threshold) for g in groups.values()],
                                    seed=policy['seed'], draws=policy['draws'])
        curve.append(p)
    def strata_report(strata):
        return {k: [_point(_counts(*v, t), t) for t in thresholds] for k, v in strata.items()}
    return dict(scope='synthetic_binary_assurance', clinical_eligible=False,
                policy_sha256=expected_sha256, test_sha256=canonical_sha256(rows),
                status_counts=_status_counts(rows), raw_reliability=_reliability(rows, raw, policy['bins']),
                calibrated_reliability=_reliability(rows, scaled, policy['bins']),
                risk_coverage=curve, by_group=strata_report(groups), by_site=strata_report(sites))
