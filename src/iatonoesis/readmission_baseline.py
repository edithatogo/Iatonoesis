"""Synthetic B07 baseline engineering only; no external records or model calls."""
import json
import math
import random
import statistics
from itertools import groupby

from .metric_extensions import calibration
from .readmission_audit import SEED, group_partition
from .readmission_cohort import DISCHARGE_FEATURES, feature_vector

NUMERIC = frozenset(('number_outpatient', 'number_emergency', 'number_inpatient',
                     'time_in_hospital', 'num_lab_procedures', 'num_procedures', 'num_medications'))
UNKNOWN = '__UNKNOWN__'
UNSEEN = '__UNSEEN__'
NOT_MEASURED = '__NOT_MEASURED__'
L2 = .01
ITERATIONS = 250
THRESHOLDS = (.05, .10, .15, .20, .25, .30)


def _count(value):
    if value == UNKNOWN:
        return None
    if not isinstance(value, str) or not value.isascii() or not value.isdecimal() or len(value) > 9:
        raise ValueError('invalid numeric feature')
    return math.log1p(int(value))


def fit_encoder(rows):
    if not rows or not rows[0] or not set(rows[0]) <= set(DISCHARGE_FEATURES):
        raise ValueError('invalid development features')
    fields = sorted(rows[0])
    if any(set(r) != set(fields) for r in rows):
        raise ValueError('inconsistent feature keys')
    spec = {}
    for field in fields:
        if field in NUMERIC:
            values = [v for r in rows if (v := _count(r[field])) is not None]
            median = statistics.median(values) if values else 0.
            scale = max(.1, statistics.pstdev(values)) if values else 1.
            spec[field] = ('numeric', median, scale)
        else:
            values = {r[field] for r in rows}
            if any(not isinstance(v, str) or not v or v == UNSEEN for v in values):
                raise ValueError('invalid categorical feature')
            spec[field] = ('category', sorted(values | {UNKNOWN, NOT_MEASURED}))
    return spec


def encode(spec, row):
    if set(row) != set(spec):
        raise ValueError('unexpected feature keys')
    out = {}
    for field, (kind, *params) in spec.items():
        if kind == 'numeric':
            median, scale = params
            value = _count(row[field])
            out[field] = 0. if value is None else (value - median) / scale
            out[field + ':missing'] = float(value is None)
        else:
            value = row[field]
            if not isinstance(value, str) or not value or value == UNSEEN:
                raise ValueError('invalid categorical feature')
            out[field + '=' + (value if value in params[0] else UNSEEN)] = 1.
    return out


def _sigmoid(z):
    e = math.exp(-abs(z))
    return 1 / (1 + e) if z >= 0 else e / (1 + e)


def probability(weights, row):
    return _sigmoid(weights['__bias__'] + sum(weights.get(k, 0.) * v for k, v in row.items()))


def fit_logistic(rows, labels):
    if not rows or len(rows) != len(labels) or set(labels) != {0, 1}:
        raise ValueError('paired development rows with both binary classes required')
    if any(not r or '__bias__' in r or any(not math.isfinite(v) for v in r.values()) for r in rows):
        raise ValueError('invalid encoded features')
    n = len(rows)
    keys = sorted({k for r in rows for k in r})
    w = dict.fromkeys(keys, 0.)
    w['__bias__'] = math.log(sum(labels) / (n - sum(labels)))
    # Conservative full-batch step from a bound on the logistic Hessian; fixed budget, not a convergence guarantee.
    step = 1 / (.25 * (1 + sum(sum(v*v for v in r.values()) for r in rows) / n) + L2)
    for _ in range(ITERATIONS):
        gradient = {k: L2*w[k] for k in keys}
        gradient['__bias__'] = 0.  # Intercept is intentionally unpenalised.
        for row, y in zip(rows, labels, strict=True):
            error = (probability(w, row) - y) / n
            gradient['__bias__'] += error
            for k, v in row.items():
                gradient[k] += error * v
        for k, g in gradient.items():
            w[k] -= step * g
    return w


def metrics(labels, probabilities):
    out = calibration(labels, probabilities)
    n, positives = len(labels), sum(labels)
    tp = fp = area = ap = 0.
    for _, tied in groupby(sorted(zip(probabilities, labels), reverse=True), key=lambda pair: pair[0]):
        block = [y for _, y in tied]
        p, q = sum(block), len(block) - sum(block)
        area += q * (tp + p / 2)
        tp += p
        fp += q
        # Non-interpolated average precision: recall increment times precision at the block end.
        ap += p * tp / (tp + fp)
    out.update(n=n, positives=positives, prevalence=positives/n,
               auroc=area/(positives*(n-positives)) if 0 < positives < n else None,
               average_precision=ap/positives if positives else None,
               decision_curve=[])
    for t in THRESHOLDS:
        tp = sum(y == 1 and p >= t for y, p in zip(labels, probabilities, strict=True))
        fp = sum(y == 0 and p >= t for y, p in zip(labels, probabilities, strict=True))
        odds = t / (1-t)
        out['decision_curve'].append({'threshold': t, 'model': (tp-fp*odds)/n,
                                      'all': (positives-(n-positives)*odds)/n, 'none': 0.})
    return out


def synthetic_partitions():
    """Generated fixture, not a clinical simulator or independent clinical reference."""
    rng = random.Random(SEED)
    parts = {p: [] for p in ('development', 'calibration', 'test')}
    for i in range(1, 241):
        patient = str(i)
        for _ in range(2 if i % 4 == 0 else 1):
            prior = rng.randrange(5)
            stay = rng.randrange(1, 13)
            measured = rng.random() < .3
            raw = dict(age=rng.choice(('[40-50)', '[50-60)', '[60-70)')), admission_type_id='1',
                       admission_source_id=rng.choice(('1', '7', '17')), number_outpatient=str(rng.randrange(3)),
                       number_emergency=str(rng.randrange(3)), number_inpatient=str(prior),
                       time_in_hospital=str(stay), num_lab_procedures=str(rng.randrange(20, 60)),
                       num_procedures=str(rng.randrange(4)), num_medications=str(rng.randrange(5, 25)),
                       max_glu_serum='None', A1Cresult='>8' if measured else 'None', insulin='Steady',
                       metformin='No', change='No', diabetesMed='Yes')
            y = int(rng.random() < _sigmoid(-3 + .45*prior + .13*stay))
            parts[group_partition(patient)].append((patient, raw, y))
    groups = {p: {g for g, _, _ in rows} for p, rows in parts.items()}
    overlap = sum(len(groups[a] & groups[b]) for a, b in (('development', 'calibration'), ('development', 'test'), ('calibration', 'test')))
    if not all(parts.values()):
        raise ValueError('empty synthetic partition')
    if overlap:
        raise ValueError('synthetic patient groups overlap')
    return parts, groups, overlap


def synthetic_scores(parts):
    development = parts['development']
    labels = [y for _, _, y in development]
    scores = {p: {'prevalence': [sum(labels)/len(labels)]*len(parts[p])}
              for p in ('calibration', 'test')}
    for name, admission in (('admission_logistic', True), ('discharge_logistic', False)):
        train = [feature_vector(raw, admission_only=admission) for _, raw, _ in development]
        enc = fit_encoder(train)
        w = fit_logistic([encode(enc, x) for x in train], labels)
        for p in scores:
            scores[p][name] = [probability(w, encode(enc, feature_vector(raw, admission_only=admission)))
                               for _, raw, _ in parts[p]]
    return scores


def run_synthetic():
    parts, groups, overlap = synthetic_partitions()
    test_labels = [y for _, _, y in parts['test']]
    arms = {name: metrics(test_labels, scores) for name, scores in synthetic_scores(parts)['test'].items()}
    return {'schema_version': '0.1.0', 'benchmark': 'B07', 'seed': SEED,
            'scope': 'synthetic_engineering_only', 'clinical_fit': False, 'qualification': 'not_qualified',
            'patient_group_overlap': overlap, 'partitions': {p: {'rows': len(rows), 'groups': len(groups[p])} for p, rows in parts.items()},
            'configuration': {'l2': L2, 'iterations': ITERATIONS, 'recalibration': 'not_run', 'uncertainty': 'not_run'},
            'arms': arms}


if __name__ == '__main__':
    print(json.dumps(run_synthetic(), sort_keys=True, allow_nan=False))
