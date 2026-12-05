"""Synthetic B07 assurance: separate calibration and patient-cluster uncertainty."""
import json
import math
import random
import statistics
from collections import defaultdict

from .readmission_audit import SEED
from .readmission_baseline import _sigmoid, metrics, synthetic_partitions, synthetic_scores
from .metric_extensions import calibration

EPS = 1e-6
DRAWS = 500
SLOPE_BOUND = 64.


def _logit(p):
    if type(p) not in (int, float) or not math.isfinite(p) or not 0 <= p <= 1:
        raise ValueError('invalid probability')
    q = max(EPS, min(1-EPS, p))
    return math.log(q / (1-q))


def _offset(x, prevalence):
    center = _logit(prevalence)
    lo, hi = center - max(x), center - min(x)
    for _ in range(48):
        mid = (lo + hi) / 2
        if sum(_sigmoid(mid + v) for v in x)/len(x) > prevalence:
            hi = mid
        else:
            lo = mid
    return (lo + hi)/2


def fit_calibration(labels, probabilities):
    """Fit unpenalised logit recalibration; constant/separated scores stay explicit."""
    summary = calibration(labels, probabilities)
    x = [_logit(p) for p in probabilities]
    prevalence = sum(labels)/summary['n']
    out = dict(status='unavailable_single_class', intercept=None, slope=None, offset_intercept=None)
    if not 0 < prevalence < 1:
        return out
    out['offset_intercept'] = _offset(x, prevalence)
    if max(x) == min(x):
        return dict(out, status='constant_scores')
    pos = [v for v, y in zip(x, labels, strict=True) if y == 1]
    neg = [v for v, y in zip(x, labels, strict=True) if y == 0]
    if min(pos) >= max(neg) or max(pos) <= min(neg):
        return dict(out, status='unavailable_separation')
    center, scale = statistics.mean(x), statistics.pstdev(x)
    z = [(v-center)/scale for v in x]

    # ponytail: profile likelihood bisection is bounded and adequate for the small synthetic fixture;
    # qualify a vectorised statistical implementation before real-cohort evaluation.
    def profile(b):
        a = _offset([b*v for v in z], prevalence)
        score = sum(v*(y-_sigmoid(a+b*v)) for v, y in zip(z, labels, strict=True))
        return a, score

    lo, hi = -SLOPE_BOUND, SLOPE_BOUND
    if profile(lo)[1] <= 0 or profile(hi)[1] >= 0:
        return dict(out, status='unavailable_slope_bound')
    for _ in range(48):
        mid = (lo+hi)/2
        if profile(mid)[1] > 0:
            lo = mid
        else:
            hi = mid
    b = (lo+hi)/2
    a, score = profile(b)
    if abs(score)/len(z) > 1e-7:
        return dict(out, status='unavailable_convergence')
    slope = b/scale
    return dict(out, status='fitted', intercept=a-slope*center, slope=slope)


def apply_recalibration(fit, probabilities):
    if fit['status'] == 'constant_scores':
        a, b = fit['offset_intercept'], 1.
    elif fit['status'] == 'fitted':
        a, b = fit['intercept'], fit['slope']
    else:
        raise ValueError('unavailable recalibration')
    return [_sigmoid(a+b*_logit(p)) for p in probabilities]


def _measures(y, p):
    m = metrics(y, p)
    out = {k: m[k] for k in ('auroc', 'average_precision', 'brier')}
    if m['auroc'] is None:
        out['average_precision'] = None  # No discrimination comparison on single-class resamples.
    out.update({f"nb_{item['threshold']:.2f}": item['model'] for item in m['decision_curve']})
    return out


def paired_cluster_intervals(labels, groups, scores, pairs, *, draws=DRAWS, seed=SEED):
    """Conditional paired 95% percentile intervals, encounter-weighted, resampling whole groups."""
    if (not labels or len(labels) != len(groups) or not all(isinstance(g, str) and g for g in groups)
            or type(draws) is not int or not 20 <= draws <= 2000 or not pairs
            or any(a == b or a not in scores or b not in scores for a, b in pairs)
            or any(len(p) != len(labels) for p in scores.values())):
        raise ValueError('invalid paired bootstrap inputs')
    point = {name: _measures(labels, p) for name, p in scores.items()}
    clustered = defaultdict(list)
    for i, g in enumerate(groups):
        clustered[g].append(i)
    blocks = [clustered[g] for g in sorted(clustered)]
    if len(blocks) < 2:
        raise ValueError('at least two independent groups required')
    rng = random.Random(seed)
    differences = {(a, b): {k: [] for k in point[a]} for a, b in pairs}
    for _ in range(draws):
        idx = [i for block in rng.choices(blocks, k=len(blocks)) for i in block]
        y = [labels[i] for i in idx]
        current = {name: _measures(y, [p[i] for i in idx]) for name, p in scores.items()}
        for (a, b), observed in differences.items():
            for key, values in observed.items():
                left, right = current[a][key], current[b][key]
                if left is not None and right is not None:
                    values.append(right-left)
    out = {}
    for (a, b), observed in differences.items():
        comparison = {}
        for key, values in observed.items():
            values.sort()
            n = len(values)
            left, right = point[a][key], point[b][key]
            lower = upper = None
            if n >= math.ceil(.95*draws) and left is not None and right is not None:
                lower, upper = values[math.floor(.025*(n-1))], values[math.ceil(.975*(n-1))]
            comparison[key] = dict(difference=right-left if left is not None and right is not None else None,
                                   lower=lower, upper=upper, valid_draws=n)
        out[f'{b}_minus_{a}'] = comparison
    return dict(groups=len(blocks), encounters=len(labels), draws=draws, seed=seed,
                method='paired_patient_cluster_percentile_conditional', comparisons=out)


def run_assurance():
    parts, _, _ = synthetic_partitions()
    scores = synthetic_scores(parts)
    cal_y = [y for _, _, y in parts['calibration']]
    test_y = [y for _, _, y in parts['test']]
    groups = [g for g, _, _ in parts['test']]
    fits = {name: fit_calibration(cal_y, p) for name, p in scores['calibration'].items()}
    raw = scores['test']
    adjusted = {name: apply_recalibration(fits[name], p) for name, p in raw.items()
                if fits[name]['status'] in ('fitted', 'constant_scores')}
    all_scores = dict(raw, **{name+'_adjusted': p for name, p in adjusted.items()})
    pairs = [('prevalence', 'admission_logistic'), ('prevalence', 'discharge_logistic'),
             ('admission_logistic', 'discharge_logistic')]
    pairs += [(name, name+'_adjusted') for name in adjusted]
    return dict(schema_version='0.1.0', benchmark='B07-P', scope='synthetic_engineering_only',
                clinical_fit=False, qualification='not_qualified', calibration_rows=len(cal_y),
                calibration_fit=fits, raw_metrics={name: metrics(test_y, p) for name, p in raw.items()},
                recalibrated_metrics={name: metrics(test_y, p) for name, p in adjusted.items()},
                test_diagnostics={name: fit_calibration(test_y, p) for name, p in all_scores.items()},
                bootstrap=paired_cluster_intervals(test_y, groups, all_scores, pairs),
                limitations=['Test calibration fits are descriptive only, never used to alter test scores.',
                             'Intervals condition on development and calibration fits; no training uncertainty.',
                             'Synthetic outcomes are generated; no clinical validity or treatment-benefit inference.'])


if __name__ == '__main__':
    print(json.dumps(run_assurance(), sort_keys=True, allow_nan=False))
