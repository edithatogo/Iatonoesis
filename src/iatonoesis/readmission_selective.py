"""B07 synthetic selective prediction; no external records, models or clinical decisions."""
import json
import math
from collections import Counter

from .metric_extensions import calibration
from .readmission_baseline import synthetic_partitions, synthetic_scores

ALPHAS = (.05, .10, .20)
CONFIDENCE = (.50, .60, .70, .80, .90, .95)


def _validate_groups(labels, probabilities, groups):
    calibration(labels, probabilities)
    if len(groups) != len(labels) or not all(isinstance(g, str) and g for g in groups):
        raise ValueError('invalid patient groups')


def _unit_interval(p):
    return type(p) in (int, float) and math.isfinite(p) and 0 <= p <= 1


def fit_group_conformal(labels, probabilities, groups, *, alpha):
    """One maximum nonconformity per calibration patient, not per encounter."""
    _validate_groups(labels, probabilities, groups)
    if not _unit_interval(alpha) or not 0 < alpha < 1:
        raise ValueError('invalid alpha')
    maxima = {}
    for y, p, group in zip(labels, probabilities, groups, strict=True):
        score = 1-p if y == 1 else p
        maxima[group] = max(maxima.get(group, 0.), score)
    n = len(maxima)
    rank = math.ceil((n+1)*(1-alpha))
    q = sorted(maxima.values())[rank-1] if rank <= n else 1.
    return dict(alpha=alpha, groups=n, encounters=len(labels), rank=rank, threshold=q,
                status='trivial_all_labels' if rank > n else 'fitted')


def prediction_set(probability, threshold):
    if not _unit_interval(probability) or not _unit_interval(threshold):
        raise ValueError('invalid probability or conformal threshold')
    return tuple(label for label, score in ((0, probability), (1, 1-probability)) if score <= threshold)


def evaluate_sets(labels, probabilities, groups, threshold):
    _validate_groups(labels, probabilities, groups)
    counts = Counter()
    simultaneous = {}
    covered = singleton_errors = 0
    for y, p, group in zip(labels, probabilities, groups, strict=True):
        candidates = prediction_set(p, threshold)
        hit = y in candidates
        covered += hit
        simultaneous[group] = simultaneous.get(group, True) and hit
        counts[len(candidates)] += 1
        singleton_errors += len(candidates) == 1 and not hit
    n, g = len(labels), len(simultaneous)
    return dict(encounters=n, groups=g, encounter_coverage=covered/n,
                group_simultaneous_coverage=sum(simultaneous.values())/g,
                singleton_count=counts[1], empty_count=counts[0], both_count=counts[2],
                singleton_fraction=counts[1]/n, abstention_fraction=(counts[0]+counts[2])/n,
                singleton_error_rate=singleton_errors/counts[1] if counts[1] else None)


def confidence_curve(labels, probabilities):
    calibration(labels, probabilities)
    out = []
    for threshold in CONFIDENCE:
        chosen = [(y, p) for y, p in zip(labels, probabilities, strict=True) if max(p, 1-p) >= threshold]
        errors = sum(y != int(p >= .5) for y, p in chosen)
        out.append(dict(threshold=threshold, accepted=len(chosen), coverage=len(chosen)/len(labels),
                        selective_error_rate=errors/len(chosen) if chosen else None))
    return out


def run_selective():
    parts, groups, overlap = synthetic_partitions()
    scores = synthetic_scores(parts)
    cal_y = [y for _, _, y in parts['calibration']]
    test_y = [y for _, _, y in parts['test']]
    cal_g = [g for g, _, _ in parts['calibration']]
    test_g = [g for g, _, _ in parts['test']]
    arms = {}
    for name, raw in scores['test'].items():
        fits = [fit_group_conformal(cal_y, scores['calibration'][name], cal_g, alpha=a) for a in ALPHAS]
        arms[name] = dict(confidence_curve=confidence_curve(test_y, raw),
                          conformal=[dict(fit=fit, test=evaluate_sets(test_y, raw, test_g, fit['threshold'])) for fit in fits])
    return dict(schema_version='0.1.0', benchmark='B07-P', scope='synthetic_engineering_only',
                clinical_fit=False, qualification='not_qualified', score_origin='development_only_raw',
                calibration_groups=len(groups['calibration']), test_groups=len(groups['test']),
                patient_group_overlap=overlap, arms=arms,
                limitations=['Raw scores only: fitting a recalibrator on these same calibration labels would invalidate ordinary split-conformal coverage.',
                             'Simultaneous label coverage for a new patient cluster requires exchangeable calibration and test patient clusters and the same fixed scoring rule; not a guarantee for historical UCI or shifted populations.',
                             'Singleton classification is not a treatment or screening decision; fixed confidence curves are descriptive, not clinical thresholds.'])


if __name__ == '__main__':
    print(json.dumps(run_selective(), sort_keys=True, allow_nan=False))
