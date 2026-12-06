"""Opt-in differential numerical check; synthetic scores, no network or model."""
import json
import platform
import numpy as np
import scipy
from scipy.special import softmax
import sklearn
from sklearn.metrics import brier_score_loss, log_loss

from iatonoesis.run_contracts import canonical_sha256
from iatonoesis.selective_assurance import freeze_calibration, evaluate_frozen
from iatonoesis.selective_choice import freeze_choice, evaluate_choice

SEED = 17
GRID = [.5, 1., 2., 4.]
THRESHOLDS = [.5, .75, .9]
TUPLE = 'a' * 64


def check(k):
    rng = np.random.default_rng(SEED + k)
    labels = [str(i) for i in range(k)]
    probs = rng.dirichlet(np.ones(k), size=240)
    targets = rng.integers(0, k, size=240)
    targets[:k] = np.arange(k)
    rows = []
    for i, (p, y) in enumerate(zip(probs, targets)):
        row = dict(id=f'r{i}', split='calibration' if i < 120 else 'test',
                   group=f'g{i//3}', site='cal' if i < 120 else 'test',
                   target=int(y) if k == 2 else str(y), status='scored')
        if k == 2:
            row['probability'] = float(p[1])
        else:
            row['probabilities'] = dict(zip(labels, map(float, p)))
        rows.append(row)
    cfg = dict(tuple_sha256=TUPLE, temperatures=GRID, thresholds=THRESHOLDS,
               bins=10, seed=SEED, draws=100, site_disjoint=True, data_class='synthetic')
    if k == 2:
        fit = freeze_calibration(rows[:120], **cfg)
        evaluator = evaluate_frozen
    else:
        fit = freeze_choice(rows[:120], labels=labels, severe_pairs=[[str(k-1), '0']], **cfg)
        evaluator = evaluate_choice
    got = evaluator(rows[120:], fit, expected_sha256=canonical_sha256(fit),
                    tuple_sha256=TUPLE, data_class='synthetic')
    # Independently use SciPy softmax and scikit-learn scoring on fixed arrays.
    losses = [log_loss(targets[:120], softmax(np.log(probs[:120])/t, axis=1), labels=list(range(k)))
              for t in GRID]
    np.testing.assert_allclose(fit['losses'], losses, rtol=0, atol=1e-12)
    expected_t = GRID[int(np.argmin(losses))]
    assert fit['temperature'] == expected_t
    y = targets[120:]
    scaled = softmax(np.log(probs[120:])/expected_t, axis=1)
    raw = probs[120:]
    refs = [brier_score_loss((y == j).astype(int), scaled[:, j]) for j in range(k)]
    raw_refs = [brier_score_loss((y == j).astype(int), raw[:, j]) for j in range(k)]
    if k == 2:
        actual = [got['calibrated_reliability'][name]['brier'] for name in ('negative','positive')]
        raw_actual = [got['raw_reliability'][name]['brier'] for name in ('negative','positive')]
        nll_error = None
    else:
        actual = [got['calibrated_reliability']['classwise'][name]['brier'] for name in labels]
        raw_actual = [got['raw_reliability']['classwise'][name]['brier'] for name in labels]
        nll_error = abs(got['calibrated_reliability']['nll'] - log_loss(y, scaled, labels=list(range(k))))
        assert nll_error < 1e-12
    np.testing.assert_allclose(actual, refs, atol=1e-12, rtol=0)
    np.testing.assert_allclose(raw_actual, raw_refs, atol=1e-12, rtol=0)
    pred = scaled.argmax(axis=1)
    for t, point in zip(THRESHOLDS, got['risk_coverage']):
        selected = scaled.max(axis=1) >= t
        severe = y == k-1
        expected = (len(y), int(selected.sum()), int((selected & (pred != y)).sum()),
                    int(severe.sum()), int((selected & severe & (pred == 0)).sum()))
        assert tuple(point[key] for key in ('attempted','accepted','errors','severe_total','severe_false_accepts')) == expected
    return dict(classes=k, calibration_n=120, test_n=120, temperature=expected_t,
                max_grid_loss_absolute_difference=float(np.max(np.abs(np.asarray(losses)-fit['losses']))),
                max_calibrated_brier_absolute_difference=float(np.max(np.abs(np.asarray(actual)-refs))),
                max_raw_brier_absolute_difference=float(np.max(np.abs(np.asarray(raw_actual)-raw_refs))),
                nll_absolute_difference=nll_error, threshold_counts_match=True)


if __name__ == '__main__':
    print(json.dumps(dict(schema_version='0.1.0', scope='synthetic_numerical_differential_only',
                          python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                          sklearn=sklearn.__version__, seed=SEED, tolerance=1e-12,
                          cases=[check(2),check(3),check(5)]), indent=2, sort_keys=True))
