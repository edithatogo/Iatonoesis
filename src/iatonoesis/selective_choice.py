"""Synthetic exclusive-Choice assurance; reuse the binary research scaffolding."""
import math

from .metric_extensions import calibration
from .run_contracts import canonical_sha256
from .selective_assurance import (
    STATUSES, _config, _digest, _identifier, _intervals, _number, _point,
    _status_counts, _strata,
)

FIELDS = {'id', 'split', 'group', 'site', 'target', 'probabilities', 'status'}


def _choice_config(labels, severe_pairs):
    if (not isinstance(labels, (list, tuple)) or not 2 <= len(labels) <= 16
            or not all(_identifier(x) for x in labels) or len(set(labels)) != len(labels)):
        raise ValueError('invalid ordered labels')
    if not isinstance(severe_pairs, (list, tuple)) or not all(
        isinstance(pair, (list, tuple)) and len(pair) == 2 and pair[0] in labels
        and pair[1] in labels and pair[0] != pair[1] for pair in severe_pairs
    ) or len({tuple(p) for p in severe_pairs}) != len(severe_pairs):
        raise ValueError('invalid severe error pairs')


def _rows(rows, split, labels):
    if not isinstance(rows, (list, tuple)) or not 1 <= len(rows) <= 2000:
        raise ValueError('bounded nonempty rows required')
    seen = set()
    for r in rows:
        if type(r) is not dict or set(r) != FIELDS:
            raise ValueError('invalid row fields')
        if r['split'] != split:
            raise ValueError('wrong partition')
        if not all(_identifier(r[k]) for k in ('id', 'group', 'site')) or r['id'] in seen:
            raise ValueError('invalid or duplicate row identity')
        seen.add(r['id'])
        if r['target'] not in labels:
            raise ValueError('invalid target')
        if r['status'] not in STATUSES:
            raise ValueError('invalid attempt status')
        p = r['probabilities']
        if r['status'] == 'scored':
            if (type(p) is not dict or set(p) != set(labels)
                    or not all(_number(v) and 0 <= v <= 1 for v in p.values())
                    or abs(math.fsum(p.values()) - 1) > 1e-9):
                raise ValueError('invalid exclusive probabilities')
        elif p is not None:
            raise ValueError('non-scored row must not contain probabilities')
    return sorted(rows, key=lambda r: r['id'])


def _scale(p, labels, temperature):
    if p is None:
        return None
    if temperature == 1:
        total = math.fsum(p.values())
        return {k: p[k]/total for k in labels}
    # Shift in log space before division: zeros remain zero; avoid overflow.
    maximum = math.log(max(p.values()))
    values = [math.exp((math.log(p[k])-maximum)/temperature) if p[k] else 0. for k in labels]
    total = math.fsum(values)
    return {k: v/total for k, v in zip(labels, values)}


def _loss(rows, labels, temperature):
    return -math.fsum(math.log(max(1e-15, _scale(r['probabilities'], labels, temperature)[r['target']]))
                      for r in rows) / len(rows)


def freeze_choice(rows, *, labels, severe_pairs, tuple_sha256, temperatures, thresholds,
                  bins, seed, draws, site_disjoint, data_class):
    """Fit temperature on calibration only, preserving ordered labels and error direction."""
    if data_class != 'synthetic':
        raise ValueError('synthetic inputs only')
    _config(tuple_sha256, temperatures, thresholds, bins, seed, draws, site_disjoint)
    _choice_config(labels, severe_pairs)
    rows = _rows(rows, 'calibration', labels)
    scored = [r for r in rows if r['status'] == 'scored']
    if {r['target'] for r in scored} != set(labels):
        raise ValueError('calibration needs all classes')
    if len({r['group'] for r in scored}) < 2:
        raise ValueError('calibration needs two groups')
    losses = [_loss(scored, labels, t) for t in temperatures]
    best = min(range(len(losses)), key=lambda i: (losses[i], abs(temperatures[i]-1), temperatures[i]))
    return dict(schema_version='0.1.0', scope='synthetic_exclusive_choice', tuple_sha256=tuple_sha256,
                labels=list(labels), severe_pairs=[list(p) for p in severe_pairs],
                calibration_sha256=canonical_sha256(rows), calibration_counts=_status_counts(rows),
                calibration_ids=[r['id'] for r in rows], calibration_groups=sorted({r['group'] for r in rows}),
                calibration_sites=sorted({r['site'] for r in rows}), temperatures=list(temperatures),
                temperature=temperatures[best], losses=losses, thresholds=list(thresholds), bins=bins,
                seed=seed, draws=draws, site_disjoint=site_disjoint)


def _reliability(rows, probs, labels, bins):
    scored = [(r['target'], p) for r, p in zip(rows, probs) if p is not None]
    if not scored:
        return None
    classwise = {k: calibration([int(y == k) for y, _ in scored],
                               [p[k] for _, p in scored], bins=bins) for k in labels}
    # Ties are not counted as correct top-label decisions, even when one tied label is true.
    top = [(max(p.values()), [k for k in labels if p[k] == max(p.values())], y) for y, p in scored]
    return dict(n=len(scored), brier=math.fsum(x['brier'] for x in classwise.values()),
                nll=-math.fsum(math.log(max(1e-15, p[y])) for y, p in scored)/len(scored),
                classwise=classwise, top_label=calibration([int(len(k) == 1 and k[0] == y) for _, k, y in top],
                                                         [p for p, _, _ in top], bins=bins))


def _counts(rows, probs, threshold, pairs):
    accepted = errors = severe_false = severe_total = 0
    severe_targets = {a for a, _ in pairs}
    for r, p in zip(rows, probs):
        severe_total += r['target'] in severe_targets
        if p is None:
            continue
        maximum = max(p.values())
        best = [k for k, v in p.items() if v == maximum]
        if len(best) == 1 and maximum >= threshold:
            accepted += 1
            errors += best[0] != r['target']
            severe_false += (r['target'], best[0]) in pairs
    return len(rows), accepted, errors, severe_total, severe_false


def evaluate_choice(rows, policy, *, expected_sha256, tuple_sha256, data_class):
    """Fixed-policy evaluation, no test-based fitting or selected live threshold."""
    if data_class != 'synthetic':
        raise ValueError('synthetic inputs only')
    if not _digest(expected_sha256) or canonical_sha256(policy) != expected_sha256:
        raise ValueError('policy digest mismatch')
    if policy.get('schema_version') != '0.1.0' or policy.get('scope') != 'synthetic_exclusive_choice':
        raise ValueError('invalid policy scope or version')
    if tuple_sha256 != policy['tuple_sha256']:
        raise ValueError('tuple mismatch')
    _config(tuple_sha256, policy['temperatures'], policy['thresholds'], policy['bins'],
            policy['seed'], policy['draws'], policy['site_disjoint'])
    labels = policy['labels']
    _choice_config(labels, policy['severe_pairs'])
    pairs = {tuple(p) for p in policy['severe_pairs']}
    if policy['temperature'] not in policy['temperatures']:
        raise ValueError('invalid frozen temperature')
    rows = _rows(rows, 'test', labels)
    for key, field in (('id', 'calibration_ids'), ('group', 'calibration_groups'), ('site', 'calibration_sites')):
        if key == 'site' and not policy['site_disjoint']:
            continue
        if {r[key] for r in rows} & set(policy[field]):
            raise ValueError(f'{key} overlap')
    raw = [_scale(r['probabilities'], labels, 1.) for r in rows]
    scaled = [_scale(r['probabilities'], labels, policy['temperature']) for r in rows]
    thresholds = policy['thresholds']

    def curve(probs):
        groups = _strata(rows, probs, 'group')
        out = []
        for t in thresholds:
            point = _point(_counts(rows, probs, t, pairs), t)
            point['intervals'] = _intervals([_counts(*v, t, pairs) for v in groups.values()],
                                            seed=policy['seed'], draws=policy['draws'])
            out.append(point)
        return out

    def strata(key):
        return {k: [_point(_counts(*v, t, pairs), t) for t in thresholds]
                for k, v in _strata(rows, scaled, key).items()}

    return dict(scope='synthetic_exclusive_choice', clinical_eligible=False, policy_sha256=expected_sha256,
                test_sha256=canonical_sha256(rows), status_counts=_status_counts(rows),
                raw_reliability=_reliability(rows, raw, labels, policy['bins']),
                calibrated_reliability=_reliability(rows, scaled, labels, policy['bins']),
                raw_risk_coverage=curve(raw), risk_coverage=curve(scaled),
                by_group=strata('group'), by_site=strata('site'))
