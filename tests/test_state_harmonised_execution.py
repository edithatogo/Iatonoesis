"""End-to-end synthetic execution and output-boundary checks."""
import json

import pytest

from iatonoesis import state_harmonised as m


def rows():
    out = []
    for split, n in [('development', 12), ('calibration', 10), ('test', 12)]:
        for i in range(n):
            history = [65. + i + j for j in range(6)]
            out.append(dict(id=split + str(i), split=split, history=history,
                            target=history[-1] + (i % 3) - 1.))
    return out


def test_execute_keeps_all_arms_paired_and_exports_only_aggregate_receipt():
    data = rows()
    dev = m.select_rows(data, 'development', 12, 7139)
    cal = m.select_rows(data, 'calibration', 10, 7139)
    test = [r for r in data if r['split'] == 'test']
    public, private = m.evaluate_horizon(dev, cal, test, '2019', 6, 'a' * 40,
                                         'synthetic-test', synthetic=True)
    assert public['counts'] == dict(development=12, calibration=10, test=12)
    assert len(public['receipt']['arms']) == 6
    assert all(a['status'] == 'executed' and a['metrics']['n'] == 12
               for a in public['receipt']['arms'])
    assert public['receipt']['claim_boundary'] == 'synthetic_only'
    assert set(private) == {r['id'] for r in test}
    assert public['strata']['overall']['paired_difference']['ridge'] == pytest.approx(
        sum(private.values()) / len(private))
    encoded = json.dumps(public)
    assert all(r['id'] not in encoded for r in data)
    assert 'history' not in encoded
    assert 'predictions"' not in encoded


def test_fit_and_calibration_never_receive_test_rows(monkeypatch):
    data = rows()
    seen = []
    original = m.prior.fit_state

    def checked(dev):
        seen.extend(r['id'] for r in dev)
        assert all(r['split'] == 'development' for r in dev)
        return original(dev)

    monkeypatch.setattr(m.prior, 'fit_state', checked)
    dev, cal, test = ([r for r in data if r['split'] == s] for s in m.SPLITS)
    m.evaluate_horizon(dev, cal, test, '2012', 1, 'b' * 40, 'fixture', synthetic=True)
    assert set(seen) == {r['id'] for r in dev}
    with pytest.raises(ValueError):
        m.evaluate_horizon(dev + test, cal, test, '2012', 1, 'b' * 40,
                           'fixture', synthetic=True)


def test_cli_failure_is_static_and_never_leaks_source_exception(tmp_path, monkeypatch):
    from iatonoesis import state_harmonised_source as source
    output = tmp_path / 'aggregate.json'

    def fail():
        raise ValueError('secret-patient-row-and-identifier')

    monkeypatch.setattr(source, 'freeze_sources', fail)
    monkeypatch.setattr('sys.argv', ['state_harmonised', '--revision', 'a' * 40,
                                   '--output', str(output)])
    with pytest.raises(SystemExit) as exc:
        m.main()
    assert exc.value.code == 1
    result = json.loads(output.read_text())
    assert result['status'] == 'failed'
    assert result['stage'] == 'source_freeze'
    assert 'secret' not in output.read_text()


def sources_fixture():
    sources = {}
    for source in ('2019', '2012'):
        source_rows = []
        for row in rows():
            row = dict(row)
            row['id'] = source + row['id']
            target = row.pop('target')
            row['targets'] = {'1': target, '3': target + 2., '6': target + 4.}
            source_rows.append(row)
        sources[source] = dict(rows=source_rows, provenance={'scope': 'authored_fixture'})
    return sources


def test_full_synthetic_execution_matches_seed_average_and_preserves_test_support():
    sources = sources_fixture()
    result = m.evaluate(sources, 'c' * 40, synthetic=True)
    assert result['status'] == 'executed'
    assert result['design']['common_development'] == 12
    assert result['design']['common_calibration'] == 10
    assert result['design']['learning_sizes'] == [10, 12]
    for source in result['sources'].values():
        uncertainty = source['uncertainty']['largest_matched_seed_average']
        for window, runs in source['windows'].items():
            native = runs['native']
            seed_runs = list(runs['learning_curve']['12'].values())
            average = sum(r['strata']['overall']['paired_difference']['ridge'] for r in seed_runs) / 3
            assert uncertainty['windows'][window]['difference'] == pytest.approx(average)
            assert runs['largest_matched_seed_average']['overall']['paired_difference']['ridge'] == pytest.approx(average)
            for seed in ('7139', '7140', '7141'):
                small, large = (runs['learning_curve'][n][seed] for n in ('10', '12'))
                assert small['subset_sha256']['calibration'] == large['subset_sha256']['calibration']
                assert small['subset_sha256']['test'] == large['subset_sha256']['test'] == native['subset_sha256']['test']
    assert all(v['largest_matched_seed_average']['status'] == 'available' for v in result['comparisons'].values())
    encoded = json.dumps(result)
    assert all(row['id'] not in encoded for source in sources.values() for row in source['rows'])
    repeat = m.evaluate(sources, 'c' * 40, synthetic=True)
    assert repeat['deterministic_result_sha256'] == result['deterministic_result_sha256']


def test_cli_success_and_configuration_failure(tmp_path, monkeypatch):
    from iatonoesis import state_harmonised_source as source
    output = tmp_path / 'aggregate.json'
    monkeypatch.setattr(source, 'freeze_sources', sources_fixture)
    actual_evaluate = m.evaluate
    monkeypatch.setattr(m, 'evaluate', lambda sources, revision: actual_evaluate(sources, revision, synthetic=True))
    monkeypatch.setattr('sys.argv', ['state_harmonised', '--revision', 'a' * 40, '--output', str(output)])
    m.main()
    assert json.loads(output.read_text())['status'] == 'executed'
    monkeypatch.setattr('sys.argv', ['state_harmonised', '--revision', 'invalid', '--output', str(output)])
    with pytest.raises(SystemExit):
        m.main()
    assert json.loads(output.read_text())['stage'] == 'configuration'


def test_failed_model_and_changed_seed_support_are_not_silently_accepted(monkeypatch):
    data = rows()
    dev, cal, test = ([r for r in data if r['split'] == s] for s in m.SPLITS)
    monkeypatch.setattr(m, 'run_typed', lambda *args, **kwargs: {'manifest': {'arms': [{'status': 'failed'}]}})
    with pytest.raises(ValueError, match='arm failed'):
        m.evaluate_horizon(dev, cal, test, '2019', 1, 'a' * 40, 'fixture', synthetic=True)
    summaries = [{'overall': {'n': 10, 'status': 'available', 'paired_difference': {'ridge': 0}}, 'cells': {}},
                 {'overall': {'n': 11, 'status': 'available', 'paired_difference': {'ridge': 0}}, 'cells': {}}]
    with pytest.raises(ValueError, match='support'):
        m.seed_average_strata(summaries)
    with pytest.raises(ValueError, match='revision'):
        m.evaluate({}, 'not-a-revision')
