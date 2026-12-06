import copy

import pytest

from iatonoesis.partition_freeze import audit_freeze
from iatonoesis.run_contracts import canonical_sha256


def fixture():
    inputs = {'d': ['alpha'], 'c': ['beta'], 't': ['gamma']}
    refs = {'d': ['yes'], 'c': ['no'], 't': ['yes']}
    rows = [
        {'id': key, 'split': split, 'groups': {'family': key, 'site': site}, 'date': day}
        for key, split, site, day in [('d', 'development', 'A', '2020-01-01'),
                                      ('c', 'calibration', 'B', '2020-02-01'),
                                      ('t', 'test', 'C', '2020-03-01')]
    ]
    data = dict(schema_version='0.1.0', dataset_id='synthetic-fixture', kind='synthetic',
                source='original synthetic fixture', revision='a' * 40,
                sha256=canonical_sha256(inputs),
                rights=dict(status='approved', licence='MIT', evidence='original fixture'),
                reference=dict(kind='deterministic_oracle', revision='b' * 40,
                               sha256=canonical_sha256(refs)),
                rows=rows, grouping_keys=['family', 'site'])
    ledger = dict(dataset_id=data['dataset_id'], revision=data['revision'],
                  data_sha256=data['sha256'], reference_sha256=data['reference']['sha256'],
                  scope='synthetic_software_only', rights=data['rights'],
                  reference_origin='separately specified synthetic oracle',
                  exposure='published_fixture_not_confirmatory',
                  required_groups=['family', 'site'], temporal_order=True)
    return data, inputs, refs, ledger


def test_repeatable_freeze():
    args = fixture()
    result = audit_freeze(*args)
    assert result == audit_freeze(*copy.deepcopy(args))
    assert result['partition_counts'] == {'development': 1, 'calibration': 1, 'test': 1}
    assert result['manifest_sha256'] == canonical_sha256(args[0])
    assert result['ledger_sha256'] == canonical_sha256(args[3])
    assert result['confirmatory_eligible'] is False


@pytest.mark.parametrize('index,key,value,match', [
    (0, 'kind', 'public', 'synthetic'),
    (1, 'd', ['changed'], 'input hash'),
    (2, 't', ['changed'], 'reference hash'),
    (3, 'revision', 'c' * 40, 'ledger identity'),
    (3, 'scope', 'clinical', 'scope'),
    (3, 'exposure', 'unseen', 'exposure'),
    (3, 'reference_origin', '', 'reference origin'),
    (3, 'rights', {'status': 'candidate'}, 'rights'),
    (3, 'temporal_order', 1, 'temporal policy'),
    (3, 'required_groups', ['family', 'patient'], 'group'),
])
def test_bad_binding_or_scope(index, key, value, match):
    args = fixture()
    args[index][key] = value
    with pytest.raises(ValueError, match=match):
        audit_freeze(*args)


def test_site_leakage_and_time_overlap():
    args = fixture()
    args[0]['rows'][2]['groups']['site'] = 'A'
    with pytest.raises(ValueError, match='group leakage'):
        audit_freeze(*args)
    args = fixture()
    args[0]['rows'][2]['date'] = '2020-02-01'
    with pytest.raises(ValueError, match='temporal overlap'):
        audit_freeze(*args)


@pytest.mark.parametrize('bad', ['2020-02-30', '20200201', None])
def test_bad_date(bad):
    args = fixture()
    args[0]['rows'][1]['date'] = bad
    with pytest.raises(ValueError, match='date'):
        audit_freeze(*args)


def test_non_temporal_policy_explicit():
    args = fixture()
    args[3]['temporal_order'] = False
    for row in args[0]['rows']:
        del row['date']
    assert audit_freeze(*args)['temporal_order_verified'] is False


def test_missing_case_identity():
    args = fixture()
    del args[1]['t']
    args[0]['sha256'] = args[3]['data_sha256'] = canonical_sha256(args[1])
    with pytest.raises(ValueError, match='case IDs'):
        audit_freeze(*args)


def test_committed_fixture_receipt():
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / 'datasets/fixtures/t00-partition-freeze-v0.1.0'
    records = [json.loads((root / f'{name}.json').read_text())
               for name in ('manifest', 'inputs', 'references', 'rights-ledger')]
    receipt = json.loads((root / 'receipt.json').read_text())
    assert audit_freeze(*records) == receipt
    assert receipt['manifest_sha256'] == '7fcdf6c43850704597a5d5cb3bf50991fdaae6be0f7f56f5c2d3b8c193d15dfd'
    assert receipt['ledger_sha256'] == '4e3753b9d235002e8ef0a5822429e1edb2fd5412857471e395b34dc4473f1436'
