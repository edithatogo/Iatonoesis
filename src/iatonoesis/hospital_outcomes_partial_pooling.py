"""Synthetic B07-X partial pooling with fixed shrinkage of source intercepts."""
import json

from .hospital_outcomes_transport import (
    BUDGETS, DRAWS, METRICS, SCOPE, TASKS, fit_sources, generated_sources, predict, select_groups,
)
from .readmission_assurance import paired_cluster_intervals
from .readmission_baseline import L2, encode, fit_logistic, metrics, probability

# Scaling the source dummy by 0.5 gives a fourfold L2 penalty on its logit offset.
# ponytail: fixed shrinkage, not an estimated random-effect variance or a full Bayesian model.
SOURCE_SCALE = .5
ARMS = ('local', 'pooled_external', 'mixed_complete', 'mixed_partial')


def fit_mixed(sources, task, budget):
    complete = fit_sources(sources, task, budget)
    enc = complete['encoder']
    pairs = [(s['family'], r) for s in sorted(sources, key=lambda s: s['family'])
             for r in select_groups(s['partitions']['development'], complete['training_groups'][s['family']])]
    partial = fit_logistic([dict(encode(enc, r['features']), **{'source:'+family: SOURCE_SCALE})
                            for family, r in pairs], [r['labels'][task] for _, r in pairs])
    return dict(encoder=enc, complete=complete['weights'], partial=partial,
                training_groups=complete['training_groups'], training_rows=complete['training_rows'])


def predict_mixed(fit, family, rows, *, partial):
    if family not in fit['training_groups']:
        raise ValueError('unknown source for target-informed fit')
    if any(not r['group'].startswith(family+':') for r in rows):
        raise ValueError('source namespace mismatch')
    if not partial:
        return predict(dict(encoder=fit['encoder'], weights=fit['complete']), rows)
    return [probability(fit['partial'], dict(encode(fit['encoder'], r['features']),
                                            **{'source:'+family: SOURCE_SCALE})) for r in rows]


def evaluate_target(sources, task, budget, target, mixed):
    family = target['family']
    local = fit_sources([target], task, budget)
    external = fit_sources([s for s in sources if s['family'] != family], task, budget)
    test = target['partitions']['test']
    scores = dict(local=predict(local, test), pooled_external=predict(external, test),
                  mixed_complete=predict_mixed(mixed, family, test, partial=False),
                  mixed_partial=predict_mixed(mixed, family, test, partial=True))
    labels = [r['labels'][task] for r in test]
    groups = [r['group'] for r in test]
    fits = dict(local=local, pooled_external=external, mixed_complete=mixed, mixed_partial=mixed)
    arms = {name: dict(training_groups=fits[name]['training_groups'], training_rows=fits[name]['training_rows'],
                       target_development_groups=fits[name]['training_groups'].get(family, 0),
                       target_calibration_groups=0, **{k: m[k] for k in METRICS})
            for name, p in scores.items() for m in (metrics(labels, p),)}
    result = dict(test_rows=len(test), test_groups=len(set(groups)), arms=arms)
    if budget == max(BUDGETS):
        result['bootstrap'] = paired_cluster_intervals(labels, groups, scores,
            [('mixed_complete', 'mixed_partial'), ('local', 'mixed_partial'),
             ('pooled_external', 'mixed_complete')], draws=DRAWS)
    return result


def macro_summary(targets):
    result = {}
    for arm in ARMS:
        result[arm] = dict(sources=len(targets))
        for metric in ('auroc', 'average_precision', 'brier', 'ece'):
            values = [t['arms'][arm][metric] for t in targets.values() if t['arms'][arm][metric] is not None]
            result[arm][metric] = dict(mean=sum(values)/len(values) if values else None, sources=len(values))
    return result


def run():
    sources = generated_sources()
    tasks = {}
    for task in TASKS:
        budgets = {}
        for budget in BUDGETS:
            mixed = fit_mixed(sources, task, budget)
            budgets[str(budget)] = {s['family']: evaluate_target(sources, task, budget, s, mixed) for s in sources}
        tasks[task] = dict(definition=TASKS[task], budgets=budgets,
                           macro_source_summary={b: macro_summary(t) for b, t in budgets.items()})
    return dict(schema_version='0.1.0', benchmark='B07-X', scope=SCOPE, clinical_fit=False,
                clinical_pooling_authorised=False, qualification='not_admitted',
                source_offset_scale=SOURCE_SCALE, shared_l2=L2, offset_l2=L2/SOURCE_SCALE**2,
                source_families=len(sources), groups_per_source=300, rows_per_group=2, draws=DRAWS,
                tasks=tasks, limitations=[
                    'Mixed fits include target development labels; not zero-shot source-family holdout.',
                    'Fixed penalised source intercepts, shared slopes; no estimated random-effect variance.',
                    'Equal total development labels, different target-label allocations; no calibration labels used.',
                    'Conditional target-patient intervals and descriptive equal-source means; no source-level inference.',
                    'Synthetic engineering only; no clinical pooling, OMOP conformance or deployment evidence.'])


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, allow_nan=False))
