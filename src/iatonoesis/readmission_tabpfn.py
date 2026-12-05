"""Pinned TabPFN v2 CPU qualification on generated B07 cases only."""
import argparse
import json
import os
import random
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .dataset_audit import verify_bytes
from .readmission_audit import SEED
from .readmission_assurance import paired_cluster_intervals
from .readmission_baseline import metrics, synthetic_partitions, synthetic_scores
from .readmission_tabicl import TORCH_VERSION, checked_probabilities, dense_views

VERSION = '10.3.0'
REVISION = '275f19d2add9c2c0de38f9ebaded3856599fa2e7'
CHECKPOINT = 'tabpfn-v2-classifier-v2_default.ckpt'
SIZE = 29009539
SHA256 = 'cf8c519c01eaf1613ee91239006d57b1c806ff5f23ac1aeb1315ba1015210e49'
PARAMS = dict(n_estimators=4, device='cpu', n_preprocessing_jobs=1, random_state=SEED,
              fit_mode='fit_preprocessors', ignore_pretraining_limits=False,
              enable_torch_compile=False, show_progress_bar=False)


def load_runtime():
    if version('tabpfn') != VERSION or version('torch') != TORCH_VERSION:
        raise ValueError('unexpected runtime pin')
    os.environ.pop('TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD', None)
    os.environ.update(TORCH_FORCE_WEIGHTS_ONLY_LOAD='1', HF_HUB_OFFLINE='1',
                      HF_HUB_DISABLE_TELEMETRY='1', DO_NOT_TRACK='1')
    import numpy as np
    import torch
    from tabpfn import TabPFNClassifier
    random.seed(SEED)
    np.random.seed(SEED)
    torch.set_num_threads(1)
    torch.manual_seed(SEED)
    torch.use_deterministic_algorithms(True)
    return TabPFNClassifier, np.asarray, torch.serialization.get_unsafe_globals_in_checkpoint


def run_tabpfn(checkpoint):
    receipt = dict(schema_version='0.1.0', benchmark='B07-P', scope='synthetic_engineering_only',
                   clinical_fit=False, qualification='not_qualified', model='TabPFN-v2',
                   runtime_version=VERSION, torch_version=TORCH_VERSION, checkpoint_revision=REVISION,
                   parameters=PARAMS, attribution='Built with PriorLabs-TabPFN')
    try:
        if checkpoint.name != CHECKPOINT:
            raise ValueError('unexpected checkpoint filename')
        receipt['checkpoint_integrity'] = verify_bytes(checkpoint, SIZE, SHA256)
    except (OSError, ValueError) as exc:
        return dict(receipt, status='unavailable_checkpoint', error_type=type(exc).__name__)
    try:
        classifier, array, scan = load_runtime()
    except (PackageNotFoundError, ImportError, OSError, RuntimeError, ValueError) as exc:
        return dict(receipt, status='unavailable_runtime', error_type=type(exc).__name__)
    try:
        unsafe = scan(checkpoint)
        if unsafe:
            return dict(receipt, status='blocked_checkpoint_globals', unsafe_global_count=len(unsafe),
                        unsafe_globals=sorted(unsafe))
        parts, groups, overlap = synthetic_partitions()
        scores = synthetic_scores(parts)['test']
        train_y = [y for _, _, y in parts['development']]
        test_y = [y for _, _, y in parts['test']]
        for name, admission in (('admission_tabpfn_v2', True), ('discharge_tabpfn_v2', False)):
            _, data = dense_views(parts, admission_only=admission)
            model = classifier(model_path=checkpoint, **PARAMS)
            model.fit(array(data['development']), array(train_y))
            scores[name] = checked_probabilities(model, array(data['test']))
    except Exception as exc:
        # Preserve an unavailable arm; never relax the weights-only loader.
        return dict(receipt, status='failed_native_execution', error_type=type(exc).__name__)
    return dict(receipt, status='synthetic_runtime_executed', unsafe_global_count=0, patient_group_overlap=overlap,
                partitions={p: dict(rows=len(rows), groups=len(groups[p])) for p, rows in parts.items()},
                arms={name: metrics(test_y, p) for name, p in scores.items()},
                bootstrap=paired_cluster_intervals(test_y, [g for g, _, _ in parts['test']], scores,
                                                   [('admission_logistic', 'admission_tabpfn_v2'),
                                                    ('discharge_logistic', 'discharge_tabpfn_v2'),
                                                    ('admission_tabpfn_v2', 'discharge_tabpfn_v2')]),
                limitations=['Synthetic engineering only; development in-context fit, no fine-tuning.',
                             'Same development-fitted dense encoder and held-out cases as TabICL.',
                             'Fixed four-estimator CPU smoke; no full-size or clinical qualification.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = run_tabpfn(args.checkpoint)
    args.output.write_text(json.dumps(result, sort_keys=True, allow_nan=False)+'\n')
    if result['status'] != 'synthetic_runtime_executed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
