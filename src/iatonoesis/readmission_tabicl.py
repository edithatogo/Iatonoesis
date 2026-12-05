"""Optional TabICLv2 CPU qualification on generated B07 cases only."""
import argparse
import json
import math
import random
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .dataset_audit import verify_bytes
from .readmission_audit import SEED
from .readmission_assurance import paired_cluster_intervals
from .readmission_baseline import UNSEEN, encode, fit_encoder, metrics, synthetic_partitions, synthetic_scores
from .readmission_cohort import feature_vector

VERSION = '2.2.1'
TORCH_VERSION = '2.10.0+cpu'
REVISION = '4dcd344ece2c00be9e831fdd35bed57b5ad83e19'
CHECKPOINT = 'tabicl-classifier-v2-20260212.ckpt'
SIZE = 110368038
SHA256 = 'bdc7dbd5e4ff21f8f0456fcf90c6b7cdf72dbea960f2d05b19bec19f9b3d4ed0'
PARAMS = dict(n_estimators=4, batch_size=2, device='cpu', n_jobs=1, random_state=SEED,
              use_amp=False, use_fa3=False, kv_cache=False, allow_auto_download=False,
              checkpoint_version=CHECKPOINT, verbose=False)


def dense_views(parts, *, admission_only):
    views = {partition: [feature_vector(raw, admission_only=admission_only) for _, raw, _ in rows]
             for partition, rows in parts.items()}
    spec = fit_encoder(views['development'])
    # Reserve the entire development vocabulary and the unseen-category indicator.
    keys = sorted(k for field, (kind, *params) in spec.items()
                  for k in ((field, field+':missing') if kind == 'numeric' else
                            tuple(field+'='+v for v in (*params[0], UNSEEN))))
    encoded = {partition: [encode(spec, row) for row in rows] for partition, rows in views.items()}
    return keys, {partition: [[row.get(k, 0.) for k in keys] for row in rows]
                  for partition, rows in encoded.items()}


def checked_probabilities(model, rows):
    if list(model.classes_) != [0, 1]:
        raise ValueError('unexpected class order')
    pairs = [list(map(float, p)) for p in model.predict_proba(rows)]
    if len(pairs) != len(rows) or any(len(p) != 2 or not all(math.isfinite(v) and 0 <= v <= 1 for v in p)
                                      or not math.isclose(sum(p), 1., abs_tol=1e-6) for p in pairs):
        raise ValueError('invalid TabICL probabilities')
    return [p[1] for p in pairs]


def load_runtime():
    if version('tabicl') != VERSION or version('torch') != TORCH_VERSION:
        raise ValueError('unexpected runtime pin')
    import torch
    import numpy as np
    from tabicl import TabICLClassifier
    random.seed(SEED)
    np.random.seed(SEED)
    torch.set_num_threads(1)
    torch.manual_seed(SEED)
    torch.use_deterministic_algorithms(True)
    return TabICLClassifier, np.asarray


def run_tabicl(checkpoint):
    receipt = dict(schema_version='0.1.0', benchmark='B07-P', scope='synthetic_engineering_only',
                   clinical_fit=False, qualification='not_qualified', runtime_version=VERSION,
                   torch_version=TORCH_VERSION, checkpoint_revision=REVISION, parameters=PARAMS)
    try:
        receipt['checkpoint_integrity'] = verify_bytes(checkpoint, SIZE, SHA256)
    except (OSError, ValueError) as exc:
        return dict(receipt, status='unavailable_checkpoint', error_type=type(exc).__name__)
    try:
        classifier, array = load_runtime()
    except (PackageNotFoundError, ImportError, OSError, RuntimeError, ValueError) as exc:
        return dict(receipt, status='unavailable_runtime', error_type=type(exc).__name__)
    parts, groups, overlap = synthetic_partitions()
    scores = synthetic_scores(parts)['test']
    train_y = [y for _, _, y in parts['development']]
    test_y = [y for _, _, y in parts['test']]
    for name, admission in (('admission_tabicl', True), ('discharge_tabicl', False)):
        _, data = dense_views(parts, admission_only=admission)
        model = classifier(model_path=checkpoint, **PARAMS)
        model.fit(array(data['development']), array(train_y))
        scores[name] = checked_probabilities(model, array(data['test']))
    return dict(receipt, status='synthetic_runtime_executed', patient_group_overlap=overlap,
                partitions={p: dict(rows=len(rows), groups=len(groups[p])) for p, rows in parts.items()},
                arms={name: metrics(test_y, p) for name, p in scores.items()},
                bootstrap=paired_cluster_intervals(test_y, [g for g, _, _ in parts['test']], scores,
                                                   [('admission_logistic', 'admission_tabicl'),
                                                    ('discharge_logistic', 'discharge_tabicl'),
                                                    ('admission_tabicl', 'discharge_tabicl')]),
                limitations=['Synthetic engineering only; in-context learning on development rows, no fine-tuning.',
                             'Shared field views and development encoder; constant columns may be dropped by the model.',
                             'Fixed four-estimator CPU smoke; not full-size qualification or clinical evidence.'])



REPEAT_ATOL = 2**-20  # Eight float32 epsilons; aggregate probabilities, not a clinical margin.


def compare_receipts(first, second):
    """Require identical structures/discrete values; report floating-point drift separately."""
    mismatches = float_changes = 0
    max_delta = 0.

    def visit(a, b):
        nonlocal mismatches, float_changes, max_delta
        if type(a) is not type(b):
            mismatches += 1
        elif isinstance(a, dict):
            if a.keys() != b.keys():
                mismatches += 1
            else:
                for k in a:
                    visit(a[k], b[k])
        elif isinstance(a, list):
            if len(a) != len(b):
                mismatches += 1
            else:
                for x, y in zip(a, b, strict=True):
                    visit(x, y)
        elif type(a) is float:
            if not math.isfinite(a) or not math.isfinite(b) or not math.isfinite(a-b):
                mismatches += 1
            else:
                delta = abs(a-b)
                float_changes += delta != 0
                max_delta = max(max_delta, delta)
        elif a != b:
            mismatches += 1

    visit(first, second)
    executed = all(isinstance(r, dict) and r.get('status') == 'synthetic_runtime_executed'
                   for r in (first, second))
    passed = executed and mismatches == 0 and max_delta <= REPEAT_ATOL
    return dict(status='passed' if passed else 'failed', exact_values=mismatches == float_changes == 0,
                discrete_or_structural_mismatches=mismatches, float_differences=float_changes,
                max_absolute_difference=max_delta, absolute_tolerance=REPEAT_ATOL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = run_tabicl(args.checkpoint)
    args.output.write_text(json.dumps(result, sort_keys=True, allow_nan=False)+'\n')
    if result['status'] != 'synthetic_runtime_executed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
