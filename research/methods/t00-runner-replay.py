"""Bounded T00.003 replay receipt; synthetic-only, no model or network."""
import json
import platform
import random
from pathlib import Path

from iatonoesis.run_contracts import canonical_sha256
from iatonoesis.runner import run_experiment

SOURCE = 'a60ec2c47b894f85b577cdbf7d6fbdb68e0cf9f7'
SEED = 17


def execute():
    rng = random.Random(SEED)
    inputs = {name: [f'fixture-{rng.randrange(10000)}'] for name in ('d', 'c', 't1', 't2')}
    refs = {key: list(value) for key, value in inputs.items()}
    splits = {'d': 'development', 'c': 'calibration', 't1': 'test', 't2': 'test'}
    data = dict(schema_version='0.1.0', dataset_id='t00-replay', kind='synthetic',
                source='repository-authored synthetic fixture', revision=SOURCE,
                sha256=canonical_sha256(inputs),
                rights=dict(status='approved', licence='MIT', evidence='original synthetic fixture'),
                reference=dict(kind='deterministic_oracle', revision=SOURCE, sha256=canonical_sha256(refs)),
                grouping_keys=['family'], rows=[dict(id=i, split=p, groups={'family': i}) for i, p in splits.items()])
    exp = dict(schema_version='0.1.0', experiment_id='t00-replay', track_task='T00.003',
               dataset_id=data['dataset_id'], dataset_sha256=data['sha256'],
               reference_sha256=data['reference']['sha256'], split='test', case_ids=['t1', 't2'],
               primary_metric='f1', unit='case', seed=SEED,
               arms=[dict(id='rules', role='deterministic'), dict(id='review', role='deterministic'),
                     dict(id='failure', role='deterministic'), dict(id='absent', role='specialist')],
               budget=dict(max_cases=2, max_seconds=10), claim_boundary='synthetic_only')

    def fail_on_second(value):
        if value == inputs['t2']:
            raise RuntimeError('synthetic failure')
        return value

    output = run_experiment(exp, data, inputs, refs,
                            predictors={'rules': lambda v: v, 'review': lambda v: None,
                                        'failure': fail_on_second}, source_commit=SOURCE)
    return dict(dataset=data, experiment=exp, output=output)


def main():
    a, b = execute(), execute()
    for key in ('dataset', 'experiment'):
        assert a[key] == b[key]
    for key in ('predictions', 'failure_artifacts'):
        assert a['output'][key] == b['output'][key]
    for r in (a, b):
        arms = {x['id']: x for x in r['output']['manifest']['arms']}
        assert arms['rules']['metrics']['f1'] == 1
        assert arms['review']['metrics']['coverage'] == 0
        assert arms['failure']['status'] == 'failed' and arms['failure']['reason'] == 'RuntimeError'
        assert 'metrics' not in arms['failure'] and len(r['output']['failure_artifacts']['failure']) == 1
        assert arms['absent']['status'] == 'unavailable'
    receipt = dict(schema_version='0.1.0', source_commit=SOURCE, seed=SEED,
                   scope='synthetic_runner_replay_only', environment=platform.python_version(),
                   dataset_manifest_sha256=canonical_sha256(a['dataset']),
                   experiment_sha256=canonical_sha256(a['experiment']),
                   predictions_sha256=canonical_sha256(a['output']['predictions']),
                   failure_artifacts_sha256=canonical_sha256(a['output']['failure_artifacts']),
                   repeat_predictions_identical=True, repeat_failure_artifacts_identical=True,
                   runs=[a['output']['manifest'], b['output']['manifest']],
                   limitations=['isolated exact source blobs, not full checkout',
                                'observational elapsed times, not a hard timeout or performance claim'])
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
