"""Optional pinned CatBoost CPU challenger on the generated B07 fixture only."""
import json
import math
from importlib.metadata import PackageNotFoundError, version

from .readmission_audit import SEED
from .readmission_assurance import paired_cluster_intervals
from .readmission_baseline import NUMERIC, _count, metrics, synthetic_partitions, synthetic_scores
from .readmission_cohort import ADMISSION_FEATURES, DISCHARGE_FEATURES, feature_vector

VERSION = '1.2.8'
PARAMS = dict(iterations=128, depth=4, learning_rate=.05, l2_leaf_reg=3.,
              loss_function='Logloss', random_seed=SEED, thread_count=1,
              task_type='CPU', allow_writing_files=False, verbose=False,
              bootstrap_type='No', random_strength=0.)


def load_runtime():
    if version('catboost') != VERSION:
        raise ValueError('unpinned CatBoost runtime')
    from catboost import CatBoostClassifier
    return CatBoostClassifier


def prepare_views(parts, *, admission_only):
    fields = ADMISSION_FEATURES if admission_only else DISCHARGE_FEATURES
    categorical = [i for i, name in enumerate(fields) if name not in NUMERIC]
    data = {}
    for partition, rows in parts.items():
        data[partition] = []
        for _, raw, _ in rows:
            view = feature_vector(raw, admission_only=admission_only)
            values = []
            for name in fields:
                value = view[name]
                if name in NUMERIC:
                    count = _count(value)
                    value = float('nan') if count is None else count
                values.append(value)
            data[partition].append(values)
    return fields, categorical, data


def checked_scores(model, rows):
    if list(model.classes_) != [0, 1]:
        raise ValueError('unexpected class order')
    pairs = [list(map(float, p)) for p in model.predict_proba(rows)]
    if len(pairs) != len(rows) or any(len(p) != 2 or not all(math.isfinite(v) and 0 <= v <= 1 for v in p)
                                      or not math.isclose(sum(p), 1., abs_tol=1e-8) for p in pairs):
        raise ValueError('invalid CatBoost probabilities')
    return [p[1] for p in pairs]


def run_catboost():
    receipt = dict(schema_version='0.1.0', benchmark='B07-P', scope='synthetic_engineering_only',
                   clinical_fit=False, qualification='not_qualified', runtime_version=VERSION, parameters=PARAMS)
    try:
        classifier = load_runtime()
    except (PackageNotFoundError, ImportError, OSError, ValueError) as exc:
        return dict(receipt, status='unavailable_runtime', error_type=type(exc).__name__)
    parts, groups, overlap = synthetic_partitions()
    raw_scores = synthetic_scores(parts)['test']
    train_y = [y for _, _, y in parts['development']]
    test_y = [y for _, _, y in parts['test']]
    for name, admission in (('admission_catboost', True), ('discharge_catboost', False)):
        _, cats, data = prepare_views(parts, admission_only=admission)
        model = classifier(**PARAMS)
        model.fit(data['development'], train_y, cat_features=cats)
        raw_scores[name] = checked_scores(model, data['test'])
    return dict(receipt, status='synthetic_runtime_executed', patient_group_overlap=overlap,
                partitions={p: dict(rows=len(rows), groups=len(groups[p])) for p, rows in parts.items()},
                arms={name: metrics(test_y, p) for name, p in raw_scores.items()},
                bootstrap=paired_cluster_intervals(test_y, [g for g, _, _ in parts['test']], raw_scores,
                                                   [('admission_logistic', 'admission_catboost'),
                                                    ('discharge_logistic', 'discharge_catboost'),
                                                    ('admission_catboost', 'discharge_catboost')]),
                limitations=['Fixed development-only CatBoost fit; no tuning or calibration adjustment; paired intervals conditional on fits.',
                             'Native categorical handling and numeric log1p view; different encoding from logistic baseline, identical input field allowlists and rows.',
                             'Optional local CPU smoke, not full-size qualification, clinical evidence or deployment approval.'])


if __name__ == '__main__':
    result = run_catboost()
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    if result['status'] != 'synthetic_runtime_executed':
        raise SystemExit(1)
