"""Synthetic-only B07 subgroup assurance with whole-panel withholding."""
import json
from itertools import combinations

from .metric_extensions import calibration
from .readmission_assurance import fit_calibration, paired_cluster_intervals
from .readmission_baseline import metrics, synthetic_partitions, synthetic_scores

MIN_GROUPS = 10
MIN_CLASS_GROUPS = 10


def audit_panel(labels, groups, strata, scores, *, categories, draws=500):
    """Release no cells if any prespecified stratum has insufficient patient support."""
    if (not labels or len(labels) != len(groups) or len(labels) != len(strata)
            or not all(isinstance(g, str) and g for g in groups)
            or not categories or len(set(categories)) != len(categories)
            or not set(strata) <= set(categories) or len(scores) < 2
            or not all(isinstance(c, str) and c for c in categories)
            or not all(isinstance(name, str) and name for name in scores)):
        raise ValueError('invalid subgroup panel')
    for p in scores.values():
        calibration(labels, p)
    indices = {c: [i for i, s in enumerate(strata) if s == c] for c in categories}
    for idx in indices.values():
        if (len({groups[i] for i in idx}) < MIN_GROUPS or
                any(len({groups[i] for i in idx if labels[i] == y}) < MIN_CLASS_GROUPS for y in (0, 1))):
            return {'status': 'withheld_insufficient_group_or_class_support'}
    output = {}
    for category, idx in indices.items():
        y = [labels[i] for i in idx]
        g = [groups[i] for i in idx]
        predictions = {name: [p[i] for i in idx] for name, p in scores.items()}
        models = {}
        for name, p in predictions.items():
            m = metrics(y, p)
            models[name] = {k: m[k] for k in ('auroc', 'average_precision', 'brier', 'ece', 'prevalence')}
            models[name]['calibration_gap'] = sum(p)/len(p) - m['prevalence']
            models[name]['descriptive_calibration'] = fit_calibration(y, p)
        comparisons = paired_cluster_intervals(y, g, predictions, list(combinations(sorted(scores), 2)), draws=draws)
        output[category] = dict(groups=len(set(g)), encounters=len(y), models=models, comparisons=comparisons['comparisons'])
    return dict(status='released_synthetic_only', strata=output)


def run_subgroups():
    parts, _, _ = synthetic_partitions()
    rows = parts['test']
    y, g = [label for _, _, label in rows], [patient for patient, _, _ in rows]
    scores = synthetic_scores(parts)['test']
    age = [raw['age'] for _, raw, _ in rows]
    a1c = ['not_measured' if raw['A1Cresult'] == 'None' else 'measured' for _, raw, _ in rows]
    return dict(schema_version='0.1.0', benchmark='B07-P', scope='synthetic_engineering_only',
                clinical_fit=False, qualification='not_qualified', min_groups=MIN_GROUPS,
                min_class_groups=MIN_CLASS_GROUPS, panels={
                    'age_band': audit_panel(y, g, age, scores, categories=('[40-50)', '[50-60)', '[60-70)')),
                    'a1c_measurement': audit_panel(y, g, a1c, scores, categories=('measured', 'not_measured'))},
                limitations=['Whole-panel withholding is a conservative synthetic reporting control, not a sufficient privacy guarantee or statistical precision requirement.',
                             'No intersectional, race, gender, rural or institutional analysis; those require independent real-data governance and prespecified strata.',
                             'Patient groups can contribute to multiple encounter-level strata. Within-stratum bootstrap conditions on fixed fits; no between-stratum causal comparisons.'])


if __name__ == '__main__':
    print(json.dumps(run_subgroups(), sort_keys=True, allow_nan=False))
