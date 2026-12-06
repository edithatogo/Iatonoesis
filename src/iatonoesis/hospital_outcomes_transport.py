"""B07-X synthetic multi-source comparisons; never an admission or real-data pooling path."""
import hashlib
import json
import random
from collections import Counter
from copy import deepcopy

from .readmission_audit import SEED, group_partition
from .readmission_assurance import apply_recalibration, fit_calibration, paired_cluster_intervals
from .readmission_baseline import _sigmoid, encode, fit_encoder, fit_logistic, metrics, probability
from .readmission_subgroups import audit_panel

SCOPE = 'synthetic_engineering_only'
FEATURES = ('age', 'number_inpatient', 'number_emergency')
COHORTS = ('diabetes_positive', 'diabetes_negative', 'unknown')
PARTITIONS = ('development', 'calibration', 'test')
BUDGETS = (30, 60)
CALIBRATION_GROUPS = 30
DRAWS = 100
TASKS = {
    'readmission': dict(index='synthetic discharge', horizon='30 days', label='generated binary return',
                        view='shared pre-index proxies', ascertainment='complete synthetic label'),
    'prolonged_stay': dict(index='synthetic admission', horizon='index stay', label='generated stay >=7 days',
                          view='shared pre-index proxies', ascertainment='complete synthetic label'),
}
METRICS = ('n', 'positives', 'prevalence', 'auroc', 'average_precision', 'brier', 'ece')


def generated_sources():
    """Three distinct generated families, covariate and outcome shift by construction."""
    sources = []
    for s in range(3):
        family = f'synthetic_{s+1}'
        rng = random.Random(SEED + s)
        parts = {p: [] for p in PARTITIONS}
        for i in range(300):
            group = f'{family}:{i}'
            cohort = COHORTS[i % len(COHORTS)]
            latent = rng.gauss(0, .5)
            age = rng.randrange(4+s)
            for _ in range(2):
                prior = rng.randrange(4+s)
                emergency = rng.randrange(4)
                readmit = _sigmoid(-1.9 + .45*s + (.55-.12*s)*prior + .22*emergency + latent)
                stay = _sigmoid(-1.7 + .35*s + (.40-.10*s)*age + .25*prior + latent)
                parts[group_partition(group)].append(dict(group=group, cohort=cohort,
                    features=dict(age=f'[{30+10*age}-{40+10*age})', number_inpatient=str(prior),
                                  number_emergency=str(emergency)),
                    labels=dict(readmission=int(rng.random() < readmit), prolonged_stay=int(rng.random() < stay))))
        sources.append(dict(family=family, scope=SCOPE, tasks=deepcopy(TASKS), partitions=parts))
    return sources


def check_compatible(sources, task):
    """Deliberately synthetic-only: equality is not proof of clinical harmonisation."""
    if not sources or any(s['scope'] != SCOPE for s in sources):
        raise ValueError('synthetic only')
    families = [s['family'] for s in sources]
    if len(set(families)) != len(families):
        raise ValueError('independent source families required')
    if task not in TASKS or any(s['tasks'].get(task) != TASKS[task] for s in sources):
        raise ValueError('incompatible task definitions')
    seen = set()
    for s in sources:
        if set(s['partitions']) != set(PARTITIONS):
            raise ValueError('invalid partitions')
        for split in PARTITIONS:
            rows = s['partitions'][split]
            groups = Counter(r['group'] for r in rows)
            if seen.intersection(groups):
                raise ValueError('group overlap')
            if not groups or any(n != 2 for n in groups.values()):
                raise ValueError('expected two synthetic encounters per group')
            if any(not g.startswith(s['family']+':') or group_partition(g) != split for g in groups):
                raise ValueError('invalid group namespace or partition')
            if any(set(r['features']) != set(FEATURES) or r['labels'].get(task) not in (0, 1)
                   or r['cohort'] not in COHORTS for r in rows):
                raise ValueError('invalid task data')
            seen.update(groups)


def select_groups(rows, count):
    groups = sorted({r['group'] for r in rows}, key=lambda g: hashlib.sha256(f'{SEED}:budget:{g}'.encode()).digest())
    if type(count) is not int or count < 1 or count > len(groups):
        raise ValueError('insufficient group budget')
    selected = set(groups[:count])
    return [r for r in rows if r['group'] in selected]


def fit_sources(sources, task, budget):
    check_compatible(sources, task)
    if type(budget) is not int or budget < len(sources) or budget % len(sources):
        raise ValueError('invalid group budget')
    each = budget // len(sources)
    rows = [r for s in sorted(sources, key=lambda s: s['family'])
            for r in select_groups(s['partitions']['development'], each)]
    enc = fit_encoder([r['features'] for r in rows])
    w = fit_logistic([encode(enc, r['features']) for r in rows], [r['labels'][task] for r in rows])
    return dict(encoder=enc, weights=w, training_rows=len(rows), training_groups={s['family']: each for s in sources})


def predict(fit, rows):
    return [probability(fit['weights'], encode(fit['encoder'], r['features'])) for r in rows]


def evaluate_target(sources, task, budget, target):
    others = [s for s in sources if s['family'] != target['family']]
    fits = dict(local=fit_sources([target], task, budget), pooled_external=fit_sources(others, task, budget))
    fits.update({f"transfer_{s['family']}": fit_sources([s], task, budget) for s in others})
    test = target['partitions']['test']
    y = [r['labels'][task] for r in test]
    groups = [r['group'] for r in test]
    scores = {k: predict(fit, test) for k, fit in fits.items()}
    cal = select_groups(target['partitions']['calibration'], CALIBRATION_GROUPS)
    adjusted = fit_calibration([r['labels'][task] for r in cal], predict(fits['pooled_external'], cal))
    if adjusted['status'] in ('fitted', 'constant_scores'):
        fits['pooled_recalibrated'] = fits['pooled_external']
        scores['pooled_recalibrated'] = apply_recalibration(adjusted, scores['pooled_external'])
    arms = {name: dict(status='evaluated', training_groups=fits[name]['training_groups'],
                       training_rows=fits[name]['training_rows'],
                       target_calibration_groups=CALIBRATION_GROUPS if name == 'pooled_recalibrated' else 0,
                       **{k: m[k] for k in METRICS})
            for name, p in scores.items() for m in (metrics(y, p),)}
    if 'pooled_recalibrated' not in arms:
        arms['pooled_recalibrated'] = dict(status=adjusted['status'], target_calibration_groups=CALIBRATION_GROUPS)
    result = dict(test_rows=len(test), test_groups=len(set(groups)), arms=arms, target_calibration_fit=adjusted)
    if budget == max(BUDGETS):
        pairs = [('local', 'pooled_external')] + [(name, 'pooled_external') for name in scores if name.startswith('transfer_')]
        if 'pooled_recalibrated' in scores:
            pairs.append(('pooled_external', 'pooled_recalibrated'))
        result['bootstrap'] = paired_cluster_intervals(y, groups, scores, pairs, draws=DRAWS)
        result['subgroups'] = audit_panel(y, groups, [r['cohort'] for r in test],
                                          {k: scores[k] for k in ('local', 'pooled_external')},
                                          categories=COHORTS, draws=DRAWS)
    return result


def macro_summary(reports):
    out = {}
    for arm in ('local', 'pooled_external', 'pooled_recalibrated'):
        eligible = [r['arms'][arm] for r in reports.values() if r['arms'][arm]['status'] == 'evaluated']
        out[arm] = dict(sources=len(eligible), total_sources=len(reports))
        for metric in ('auroc', 'average_precision', 'brier', 'ece'):
            values = [r[metric] for r in eligible if r[metric] is not None]
            out[arm][metric] = dict(mean=sum(values)/len(values) if values else None, sources=len(values))
    return out


def run():
    sources = generated_sources()
    results = {}
    for task in TASKS:
        check_compatible(sources, task)
        reports = {str(b): {s['family']: evaluate_target(sources, task, b, s) for s in sources} for b in BUDGETS}
        results[task] = dict(definition=TASKS[task], budgets=reports,
                             macro_source_summary={b: macro_summary(r) for b, r in reports.items()})
    return dict(schema_version='0.1.0', benchmark='B07-X', scope=SCOPE, seed=SEED, clinical_fit=False,
                clinical_pooling_authorised=False, qualification='not_admitted', features=FEATURES,
                source_families=len(sources), groups_per_source=300, rows_per_group=2, draws=DRAWS,
                tasks=results, limitations=['Generated labels and cohorts; not clinical estimates or a validated OMOP transform.',
                    'Equal development-group and encounter budgets; recalibration additionally uses 30 target calibration groups.',
                    'Intervals condition on fitted models and resample target patients, not source or training uncertainty.',
                    'Equal-source means are descriptive, not pooled patient-level AUROC or meta-analysis.',
                    'ponytail: two small fixed budgets and reused logistic comparator; qualify scalable runtimes and partial pooling on admitted sources.'])


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, allow_nan=False))
