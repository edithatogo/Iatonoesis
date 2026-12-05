"""Retrospective fixed-cutoff hourly-median comparison; aggregate-only export."""
import argparse
import copy
import hashlib
import itertools
import json
import math
import random
import re
import time
from collections import Counter
from pathlib import Path
from statistics import mean

from . import measured_pilot as prior, measured_replication as replication
from .metric_extensions import continuous, conformal_radius
from .run_contracts import canonical_sha256 as digest
from .typed_results import run_typed

HORIZONS = (1, 3, 6)
SPLITS = ('development', 'calibration', 'test')
SEEDS = (7139, 7140, 7141)
ARMS = replication.ARMS
JOINT_CELLS = tuple('recency_' + a + ':missing_' + b
                    for a, b in itertools.product(('0', '1_2', '3_plus'), repeat=2))


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def project(rows, horizon):
    """Select an exact target bin, validating even ineligible source records."""
    if type(horizon) is not int or horizon not in HORIZONS:
        raise ValueError('invalid target window')
    out, seen = [], set()
    for row in rows:
        ident, split = row['id'], row['split']
        history, targets = row['history'], row['targets']
        if not isinstance(ident, str) or not ident or ident in seen or split not in SPLITS:
            raise ValueError('invalid identity or partition')
        seen.add(ident)
        if (not isinstance(history, list) or len(history) != 6
                or not all(v is None or finite(v) for v in history)
                or not isinstance(targets, dict) or set(targets) - {'1', '3', '6'}
                or not all(finite(v) for v in targets.values())
                or (targets and not any(v is not None for v in history))):
            raise ValueError('invalid recorded-value projection')
        if str(horizon) in targets:
            out.append(dict(id=ident, split=split, history=list(history), target=targets[str(horizon)]))
    return out


def select_rows(rows, split, count, seed):
    """Outcome-blind ranking; prefixes are nested and source order is irrelevant."""
    pool = [r for r in rows if r['split'] == split]
    if (split not in SPLITS or type(count) is not int or not 1 <= count <= len(pool)
            or type(seed) is not int or len({r['id'] for r in pool}) != len(pool)):
        raise ValueError('invalid subsample configuration')
    return sorted(pool, key=lambda r: (hashlib.sha256((str(seed) + '|' + r['id']).encode()).hexdigest(), r['id']))[:count]


def plan(sources):
    """Determine sample sizes using eligibility counts only, before any fitting."""
    if set(sources) != {'2019', '2012'}:
        raise ValueError('both qualified sources required')
    counts = {source: {str(h): dict(Counter(r['split'] for r in project(frozen['rows'], h)))
                      for h in HORIZONS} for source, frozen in sources.items()}
    if any(any(v.get(split, 0) < 10 for split in SPLITS)
           for windows in counts.values() for v in windows.values()):
        raise ValueError('insufficient eligible partition size')
    n = min(v['development'] for windows in counts.values() for v in windows.values())
    c = min(v['calibration'] for windows in counts.values() for v in windows.values())
    return dict(common_development=n, common_calibration=c,
                learning_sizes=sorted({max(10, n // 4), max(10, n // 2), n}),
                seeds=list(SEEDS), eligible_counts=counts, cutoff_minute=360,
                windows=list(HORIZONS), target='recorded_hourly_median_hr',
                primary='sixth_hour_ridge_minus_last_mae_at_common_sizes_averaged_over_seeds')


def joint_key(history):
    if len(history) != 6 or not any(v is not None for v in history):
        raise ValueError('six-bin observed history required')
    return ':'.join(replication.strata(history))


def joint_summary(test, predictions, radii):
    if (not test or 'last' not in predictions or set(predictions) != set(radii)
            or any(len(v) != len(test) for v in predictions.values())
            or len({r['id'] for r in test}) != len(test)):
        raise ValueError('paired predictions required')

    def summarize(indices):
        n = len(indices)
        if not n:
            return dict(n=0, status='empty', arms=None, paired_difference=None)
        targets = [test[i]['target'] for i in indices]
        metrics = {a: continuous(targets, [p[i] for i in indices], radius=radii[a])
                   for a, p in predictions.items()}
        differences = {a: mean(abs(test[i]['target'] - p[i])
                               - abs(test[i]['target'] - predictions['last'][i]) for i in indices)
                       for a, p in predictions.items() if a != 'last'}
        return dict(n=n, status='available', arms=metrics, paired_difference=differences)

    keys = [joint_key(r['history']) for r in test]
    cells = {key: summarize([i for i, value in enumerate(keys) if value == key]) for key in JOINT_CELLS}
    small = {key for key, cell in cells.items() if 0 < cell['n'] < 10}
    large = [key for key, cell in cells.items() if cell['n'] >= 10]
    complementary = min(large, key=lambda key: (-cells[key]['n'], key)) if small and large else None
    for key in small | ({complementary} if complementary else set()):
        cells[key] = dict(n=cells[key]['n'], status='suppressed_small' if key in small else 'suppressed_complementary',
                          arms=None, paired_difference=None)
    overall = summarize(list(range(len(test))))
    if overall['n'] < 10:
        overall = dict(n=len(test), status='suppressed_small', arms=None, paired_difference=None)
    return dict(overall=overall, cells=cells)


def common_standardisation(a, b):
    sources = {'2019': a, '2012': b}
    included = [key for key in JOINT_CELLS if all(
        value['cells'][key]['status'] == 'available' and value['cells'][key]['n'] >= 10
        for value in sources.values())]
    if not included:
        return dict(status='unavailable', reason='no_common_unsuppressed_joint_cells',
                    included_cells=[], support={'2019': 0, '2012': 0}, weights={}, paired_difference=None)
    support = {name: sum(value['cells'][k]['n'] for k in included) for name, value in sources.items()}
    weights = {k: mean(value['cells'][k]['n'] / support[name] for name, value in sources.items()) for k in included}
    arms = set(a['cells'][included[0]]['paired_difference'])
    if any(set(value['cells'][k]['paired_difference']) != arms for value in sources.values() for k in included):
        raise ValueError('common-support arm mismatch')
    differences = {name: {arm: sum(weights[k] * value['cells'][k]['paired_difference'][arm] for k in included)
                          for arm in sorted(arms)} for name, value in sources.items()}
    return dict(status='available', included_cells=included, support=support,
                weights=weights, paired_difference=differences)


def cluster_bootstrap(differences, seed=7139, draws=1000):
    """One subject resample carries all available windows; fitted models stay fixed."""
    windows = tuple(str(h) for h in HORIZONS)
    if (not differences or type(seed) is not int or type(draws) is not int or not 1 <= draws <= 100000
            or any(not isinstance(k, str) or not k or not v or set(v) - set(windows)
                   or not all(finite(x) for x in v.values()) for k, v in differences.items())):
        raise ValueError('invalid clustered losses or bootstrap configuration')
    rows = [differences[k] for k in sorted(differences)]
    original = {h: [row[h] for row in rows if h in row] for h in windows}
    if any(len(v) < 10 for v in original.values()):
        raise ValueError('insufficient window support for bootstrap')
    samples = {h: [] for h in windows}
    combined, rng = [], random.Random(seed)
    for _ in range(draws):
        totals, counts = dict.fromkeys(windows, 0.), dict.fromkeys(windows, 0)
        for _ in rows:
            for h, value in rng.choice(rows).items():
                totals[h] += value
                counts[h] += 1
        current = {h: totals[h] / counts[h] for h in windows if counts[h]}
        for h, value in current.items():
            samples[h].append(value)
        if len(current) == len(windows):
            combined.append(mean(current.values()))

    def interval(values, point):
        if not values:
            raise ValueError('no valid bootstrap draws')
        ordered = sorted(values)
        return dict(difference=point, lower=ordered[int(.025 * (len(ordered) - 1))],
                    upper=ordered[math.ceil(.975 * (len(ordered) - 1))], valid_draws=len(ordered))

    return dict(subject_n=len(rows), draws=draws, seed=seed,
                windows={h: dict(n=len(original[h]), **interval(samples[h], mean(original[h]))) for h in windows},
                equal_window_mean=interval(combined, mean(mean(original[h]) for h in windows)),
                uncertainty='descriptive_conditional_on_fitted_models_and_selected_training_samples')


def evaluate_horizon(dev, cal, test, source, horizon, revision, label, *, synthetic=False):
    rows = dev + cal + test
    if (source not in ('2019', '2012') or horizon not in HORIZONS
            or any(len(part) < 10 or any(r['split'] != split for r in part)
                   for part, split in zip((dev, cal, test), SPLITS))
            or len({r['id'] for r in rows}) != len(rows)):
        raise ValueError('invalid or overlapping benchmark partitions')
    start = time.perf_counter()
    model = prior.fit_state(dev)
    fit_seconds = time.perf_counter() - start
    radii, predictors = {}, {}
    for arm in ARMS:
        radius = conformal_radius([abs(r['target'] - replication.forecast(model, arm, r['history'], horizon)) for r in cal])
        radii[arm] = radius

        def predict(value, arm=arm, radius=radius):
            forecast = replication.forecast(model, arm, value['history'], horizon)
            return dict(value=forecast, lower=forecast - radius, upper=forecast + radius)

        predictors[arm] = predict
    name = 'harmonised-' + source + '-h' + str(horizon) + '-' + label
    inputs = {r['id']: dict(history=r['history'], cutoff_minute=360,
                            target_window_minutes=[360 + 60 * (horizon - 1), 360 + 60 * horizon]) for r in rows}
    refs = {r['id']: r['target'] for r in rows}
    data = dict(schema_version='0.1.0', dataset_id=name, kind='synthetic' if synthetic else 'public',
                source='authored fixture' if synthetic else 'https://physionet.org/content/challenge-' + source + '/1.0.0/',
                revision=revision, sha256=digest(inputs),
                rights=dict(status='approved', licence='MIT' if synthetic else 'CC-BY-4.0' if source == '2019' else 'ODC-By-1.0',
                            evidence='authored fixture' if synthetic else 'previously qualified public technical benchmark source; no clinical admission'),
                reference=dict(kind='deterministic_oracle' if synthetic else 'published_labels', revision=revision, sha256=digest(refs)),
                grouping_keys=['subject'], rows=[dict(id=r['id'], split=r['split'], groups={'subject': r['id']}) for r in rows])
    experiment = dict(schema_version='0.1.0', experiment_id=name, track_task='T15.001', dataset_id=name,
                      dataset_sha256=data['sha256'], reference_sha256=data['reference']['sha256'], split='test',
                      case_ids=[r['id'] for r in test], primary_metric='mae', metric_kind='continuous',
                      metric_options={'intervals': True}, unit='subject', seed=7139,
                      arms=[dict(id=a, role='deterministic' if a == 'last' else 'classical') for a in ARMS],
                      budget=dict(max_cases=len(test), max_seconds=60), claim_boundary='synthetic_only' if synthetic else 'benchmark_only')
    model_hash = digest(model)
    models = {a: dict(id=a, revision=revision, licence='MIT', weights_sha256=model_hash) for a in ARMS if a != 'last'}
    result = run_typed(experiment, data, inputs, refs, predictors=predictors, source_commit=revision, models=models)
    if any(a['status'] != 'executed' for a in result['manifest']['arms']):
        raise ValueError('typed forecast arm failed')
    predictions = {a: [r['prediction']['value'] for r in result['predictions'][a]] for a in ARMS}
    public = dict(counts=dict(development=len(dev), calibration=len(cal), test=len(test)),
                  subset_sha256={s: digest([r['id'] for r in part]) for s, part in zip(SPLITS, (dev, cal, test))},
                  fit_seconds=fit_seconds, receipt=result['manifest'], strata=joint_summary(test, predictions, radii))
    private = {r['id']: abs(r['target'] - predictions['ridge'][i]) - abs(r['target'] - predictions['last'][i])
               for i, r in enumerate(test)}
    return public, private


def seed_average_strata(summaries):
    """Average paired losses, not forecasts; never fill a suppressed cell."""
    first = summaries[0]

    def average(cells):
        initial = cells[0]
        if any((c['n'], c['status']) != (initial['n'], initial['status']) for c in cells):
            raise ValueError('seed summaries have different test support')
        paired = None if initial['paired_difference'] is None else {
            arm: mean(c['paired_difference'][arm] for c in cells) for arm in initial['paired_difference']}
        return dict(n=initial['n'], status=initial['status'], paired_difference=paired)

    return dict(summary_kind='mean_paired_losses_over_subsampling_seeds',
                overall=average([s['overall'] for s in summaries]),
                cells={k: average([s['cells'][k] for s in summaries]) for k in first['cells']})


def evaluate(sources, revision, *, synthetic=False):
    if not isinstance(revision, str) or not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('invalid source revision')
    design = plan(sources)
    output = dict(status='executed', scope='retrospective_hourly_median_state_benchmark',
                  source_commit=revision, design=design, design_sha256=digest(design), sources={}, comparisons={})
    for source in ('2019', '2012'):
        frozen = sources[source]
        runs, native_losses, matched_losses, averaged = {}, {}, {}, {}
        for horizon in HORIZONS:
            window = str(horizon)
            rows = project(frozen['rows'], horizon)
            parts = {s: [r for r in rows if r['split'] == s] for s in SPLITS}
            test = sorted(parts['test'], key=lambda r: r['id'])
            native, losses = evaluate_horizon(
                select_rows(rows, 'development', len(parts['development']), 7139),
                select_rows(rows, 'calibration', len(parts['calibration']), 7139),
                test, source, horizon, revision, 'native', synthetic=synthetic)
            for ident, value in losses.items():
                native_losses.setdefault(ident, {})[window] = value
            curve, largest_summaries, seed_losses = {}, [], []
            for size in design['learning_sizes']:
                curve[str(size)] = {}
                for seed in design['seeds']:
                    public, private = evaluate_horizon(
                        select_rows(rows, 'development', size, seed),
                        select_rows(rows, 'calibration', design['common_calibration'], seed),
                        test, source, horizon, revision, 'n' + str(size) + '-seed' + str(seed), synthetic=synthetic)
                    curve[str(size)][str(seed)] = public
                    if size == design['common_development']:
                        largest_summaries.append(public['strata'])
                        seed_losses.append(private)
            averaged[window] = seed_average_strata(largest_summaries)
            if any(set(loss) != set(seed_losses[0]) for loss in seed_losses):
                raise ValueError('seed prediction identities changed')
            for ident in seed_losses[0]:
                matched_losses.setdefault(ident, {})[window] = mean(loss[ident] for loss in seed_losses)
            runs[window] = dict(native=native, learning_curve=curve, largest_matched_seed_average=averaged[window])
        output['sources'][source] = dict(provenance=frozen['provenance'], windows=runs,
                                         uncertainty=dict(native=cluster_bootstrap(native_losses),
                                                          largest_matched_seed_average=cluster_bootstrap(matched_losses)))
    for horizon in HORIZONS:
        window = str(horizon)
        a, b = (output['sources'][s]['windows'][window] for s in ('2019', '2012'))
        output['comparisons'][window] = dict(
            native=common_standardisation(a['native']['strata'], b['native']['strata']),
            largest_matched_seed_average=common_standardisation(a['largest_matched_seed_average'], b['largest_matched_seed_average']))
    output['limitations'] = [
        'retrospective exposed cohorts, not independent confirmatory replication',
        'hour-bin median alignment convention; exact within-hour 2019 timing unavailable',
        'future recorded-target eligibility and original cohort selection remain different',
        '2019 A/B hospital systems documented; 2012 A/B challenge partitions; cross-dataset patient linkage unverified',
        'conditional within-source subject bootstrap; no between-source independence or interaction inference',
        'three subsampling seeds share test subjects; no clinical, institutional or canonical acceptance',
        'no source records, individual losses, identifiers, predictions or fitted weights exported']
    stable = copy.deepcopy(output)
    for source in stable['sources'].values():
        for window in source['windows'].values():
            variants = [window['native']] + [run for size in window['learning_curve'].values() for run in size.values()]
            for run in variants:
                run.pop('fit_seconds')
                for arm in run['receipt']['arms']:
                    arm.pop('elapsed_seconds')
    output['deterministic_result_sha256'] = digest(stable)
    return output


def main():
    from .state_harmonised_source import freeze_sources
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    stage = 'configuration'
    try:
        if not re.fullmatch(r'[0-9a-f]{40}', args.revision):
            raise ValueError('invalid source revision')
        stage = 'source_freeze'
        sources = freeze_sources()
        stage = 'benchmark'
        output = evaluate(sources, args.revision)
    except Exception as exc:
        args.output.write_text(json.dumps(dict(status='failed', stage=stage,
                                               error_type=type(exc).__name__, scope='aggregate_only')) + '\n')
        raise SystemExit(1) from None
    args.output.write_text(json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
