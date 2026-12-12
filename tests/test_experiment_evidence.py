import copy
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from iatonoesis.experiment_evidence import freeze, record, render, validate_pipeline, write_once


def pipeline():
    return dict(schema_version='0.1.0', experiment_id='E02-pilot', track_task='T01.003',
                version='0.1.0', scope='synthetic_only',
                inputs=[dict(id='source', path='src.py', label='Pinned source')],
                steps=[dict(id='prepare', label='Prepare synthetic cases', uses=['source'], produces=['cases']),
                       dict(id='score', label='Score fixed cases', uses=['cases'], produces=['results'])],
                outputs=[dict(id='results', path='result.json', label='Raw results', retention='git')])


def execution(**changes):
    return dict(run_id='fixture-1', source_commit='a'*40, command=['python', 'src.py'],
                environment={'python': '3.15.2'}, seeds={'pilot': 1}, status='executed',
                reason=None, produced_outputs=['results']) | changes


@pytest.fixture
def root(tmp_path):
    (tmp_path/'src.py').write_text('print(1)\n')
    (tmp_path/'result.json').write_text('{"n":1}\n')
    return tmp_path


def test_versions_change_with_bytes_and_run_identity(root):
    p = pipeline(); frozen = freeze(p, root)
    first = record(p, frozen, execution(), root)
    assert first == record(p, frozen, execution(), root)
    assert first['outputs'][0]['bytes'] == 8
    assert first['outputs'][0]['sha256']
    assert first['run_sha256'] != record(p, frozen, execution(run_id='fixture-2'), root)['run_sha256']
    (root/'result.json').write_text('{"n":2}\n')
    second = record(p, frozen, execution(), root)
    assert second['run_sha256'] != first['run_sha256']
    assert second['pipeline_sha256'] == first['pipeline_sha256']
    (root/'src.py').write_text('print(2)\n')
    with pytest.raises(ValueError, match='frozen inputs'):
        record(p, frozen, execution(), root)
    assert freeze(p, root) != frozen


@pytest.mark.parametrize('mutation', ['version', 'scope', 'task', 'forward', 'duplicate', 'unproduced', 'path', 'label', 'extra', 'overlap'])
def test_pipeline_rejects_incompatible_or_invalid_lineage(mutation):
    p = pipeline()
    if mutation == 'version': p['schema_version'] = '2'
    if mutation == 'scope': p['scope'] = 'clinical'
    if mutation == 'task': p['track_task'] = 'wrong'
    if mutation == 'forward': p['steps'][0]['uses'] = ['results']
    if mutation == 'duplicate': p['steps'][1]['produces'] = ['cases']
    if mutation == 'unproduced': p['outputs'][0]['id'] = 'unknown'
    if mutation == 'path': p['inputs'][0]['path'] = '../secret'
    if mutation == 'label': p['steps'][0]['label'] = '"<script>'
    if mutation == 'extra': p['steps'][0]['unexpected'] = 1
    if mutation == 'overlap': p['outputs'][0]['path'] = 'src.py'
    with pytest.raises(ValueError): validate_pipeline(p)


def test_pipeline_version_change_invalidates_snapshot(root):
    p = pipeline(); f = freeze(p, root)
    p['steps'][0]['label'] = 'Different analysis'
    with pytest.raises(ValueError, match='frozen inputs'):
        record(p, f, execution(), root)


@pytest.mark.parametrize('status', ['failed', 'skipped', 'unavailable'])
def test_nonexecuted_outputs_remain_explicitly_unavailable(root, status):
    p = pipeline(); r = record(p, freeze(p, root), execution(status=status, reason='fixture', produced_outputs=[]), root)
    assert r['outputs'][0]['state'] == 'not_produced'
    assert r['outputs'][0]['sha256'] is None
    assert r['execution']['status'] == status


@pytest.mark.parametrize('change', [dict(status='failed'), dict(status='executed', reason='bad'), dict(produced_outputs=[]), dict(produced_outputs=['other']), dict(source_commit='latest'), dict(command=[]), dict(seeds={'pilot':True}), dict(environment={}), dict(extra=True)])
def test_bad_execution_rejected(root, change):
    p = pipeline()
    with pytest.raises(ValueError): record(p, freeze(p, root), execution(**change), root)


def test_missing_bytes_and_symlink_fail_closed(root):
    p = pipeline(); f = freeze(p, root)
    (root/'result.json').unlink()
    with pytest.raises(ValueError, match='regular file'):
        record(p, f, execution(), root)
    (root/'result.json').symlink_to(root/'src.py')
    with pytest.raises(ValueError, match='symlink'):
        record(p, f, execution(), root)


def test_diagrams_share_pipeline_ids_and_are_deterministic():
    p = pipeline(); d = render(p)
    assert d == render(copy.deepcopy(p))
    assert 'step_prepare --> step_score' in d['process.mmd']
    assert 'data_source --> step_prepare' in d['lineage.mmd']
    assert 'step_score --> data_results' in d['lineage.mmd']
    assert 'RUN ||--o{ OUTPUT_ARTIFACT' in d['entities.mmd']
    ns = {'b': 'http://www.omg.org/spec/BPMN/20100524/MODEL', 'di': 'http://www.omg.org/spec/BPMN/20100524/DI'}
    xml = ET.fromstring(d['process.bpmn'])
    assert {x.attrib['id'] for x in xml.findall('.//b:task', ns)} == {'step_prepare', 'step_score'}
    assert len(xml.findall('.//b:sequenceFlow', ns)) == 3
    assert len(xml.findall('.//di:BPMNShape', ns)) == 4
    assert len(xml.findall('.//di:BPMNEdge', ns)) == 3
    assert 'isExecutable="false"' in d['process.bpmn']
    assert '```mermaid' in d['README.md']


def test_write_once_preserves_identical_bytes_and_rejects_overwrite(root):
    path = root/'record.json'
    write_once(path, '{}\n'); write_once(path, '{}\n')
    with pytest.raises(ValueError, match='immutable'):
        write_once(path, 'changed\n')
    assert path.read_text() == '{}\n'


def test_cli_capture_render_and_reject(monkeypatch, root, capsys):
    from iatonoesis.experiment_evidence import main
    p = root/'pipeline.json'; p.write_text(json.dumps(pipeline()))
    e = root/'execution.json'; e.write_text(json.dumps(execution()))
    f = root/'frozen.json'
    common = ['--pipeline', str(p), '--root', str(root)]
    monkeypatch.setattr('sys.argv', ['evidence', 'freeze', *common, '--out', str(f)])
    main()
    assert json.loads(f.read_text()) == freeze(pipeline(), root)
    monkeypatch.setattr('sys.argv', ['evidence', 'record', *common, '--frozen', str(f), '--execution', str(e), '--out', str(root/'runs')])
    main()
    r = record(pipeline(), freeze(pipeline(), root), execution(), root)
    bundle = root/'runs'/'E02-pilot'/r['run_sha256']
    assert json.loads((bundle/'run.json').read_text()) == r
    assert json.loads((bundle/'pipeline.json').read_text()) == pipeline()
    assert (bundle/'diagrams'/'process.bpmn').read_text() == render(pipeline())['process.bpmn']
    assert (bundle/'outputs'/'results').read_bytes() == (root/'result.json').read_bytes()
    monkeypatch.setattr('sys.argv', ['evidence', 'render', *common, '--out', str(root/'diagrams')])
    main()
    assert (root/'diagrams'/'process.bpmn').read_text() == render(pipeline())['process.bpmn']
    monkeypatch.setattr('sys.argv', ['evidence', 'record', *common, '--out', str(root/'runs')])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 1
    assert 'record requires' in capsys.readouterr().err


def test_retention_copies_exact_bytes_and_rejects_changed_output(root):
    from iatonoesis.experiment_evidence import retain_outputs
    p = pipeline(); value = record(p, freeze(p, root), execution(), root)
    retain_outputs(value, root, root/'bundle')
    retain_outputs(value, root, root/'bundle')
    assert (root/'bundle'/'outputs'/'results').read_bytes() == (root/'result.json').read_bytes()
    (root/'result.json').write_text('changed')
    with pytest.raises(ValueError, match='changed before retention'):
        retain_outputs(value, root, root/'bundle')


def test_ephemeral_output_is_hashed_but_not_copied(root):
    from iatonoesis.experiment_evidence import retain_outputs
    p = pipeline(); p['outputs'][0]['retention'] = 'ephemeral_artifact'
    value = record(p, freeze(p, root), execution(), root)
    retain_outputs(value, root, root/'bundle')
    assert value['outputs'][0]['bundle_path'] is None
    assert not (root/'bundle').exists()


def test_oversized_git_output_rejected(root):
    from iatonoesis.experiment_evidence import retain_outputs
    p = pipeline()
    with (root/'result.json').open('wb') as f:
        f.truncate(10*1024*1024 + 1)
    value = record(p, freeze(p, root), execution(), root)
    with pytest.raises(ValueError, match='exceeds'):
        retain_outputs(value, root, root/'bundle')
