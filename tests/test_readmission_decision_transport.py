import hashlib
import pytest
from iatonoesis.readmission_decisions import template_control
from iatonoesis.readmission_decision_transport import plan, replay, digest, verify_member


def test_exact_request_order_and_no_gold():
    first = plan('liquid/d1.3-ultra')
    second = plan('baseten/bison-1')
    assert len(first['requests']) == len(second['requests']) == 54
    assert first['fixture_sha256'] == second['fixture_sha256']
    assert first['requests'][0]['sha256'] != second['requests'][0]['sha256']
    assert first == plan('liquid/d1.3-ultra')
    a, b = [r['body'] for r in first['requests'][:2]]
    assert set(a) == {'model', 'state', 'questions'}
    assert list(a['questions']['medication']['criteria']) == list(reversed(b['questions']['medication']['criteria']))
    assert first['endpoint'] == 'https://openrouter.ai/api/alpha/decisions'
    with pytest.raises(ValueError):
        plan('arbitrary-model')


def recorded(model):
    return [{'request_sha256': r['sha256'], 'model': model,
             'response': template_control(r['body']['state'], r['body']['questions'])}
            for r in plan(model)['requests']]


def test_replay_missing_invalid_and_mismatched_results():
    model = 'liquid/d1.3-ultra'
    rows = recorded(model)
    good = replay(model, rows)
    assert good['status'] == 'complete' and good['unavailable_cases'] == 0
    assert good['execution_claim'] == 'unverified_saved_response_replay_only'
    assert replay(model, rows[:-1])['unavailable_cases'] == 1
    rows[0]['response'] = {'answers': {}}
    assert replay(model, rows)['unavailable_cases'] == 1
    with pytest.raises(ValueError):
        replay(model, rows + [rows[0]])
    with pytest.raises(ValueError):
        replay('baseten/bison-1', rows)
    with pytest.raises(ValueError):
        replay(model, [{'request_sha256': 'bad', 'model': model, 'response': {}}])


def test_git_blob_and_lfs_pointer_verification(tmp_path):
    data = b'known content'
    file = tmp_path/'code.py'
    file.write_bytes(data)
    oid = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert verify_member(file, len(data), oid)['sha256'] == hashlib.sha256(data).hexdigest()
    pointer = ('version https://git-lfs.github.com/spec/v1\noid sha256:'+hashlib.sha256(data).hexdigest()+'\nsize '+str(len(data))+'\n').encode()
    file.write_bytes(pointer)
    oid = hashlib.sha1(b'blob '+str(len(pointer)).encode()+b'\0'+pointer).hexdigest()
    assert verify_member(file, len(data), oid, lfs=True)['sha256'] == hashlib.sha256(data).hexdigest()
    with pytest.raises(ValueError):
        verify_member(file, len(data)+1, oid, lfs=True)
    with pytest.raises(ValueError):
        verify_member(file, len(data), '0'*40, lfs=True)
    link = tmp_path/'link'
    link.symlink_to(file)
    with pytest.raises(ValueError):
        verify_member(link, len(data), oid, lfs=True)


def test_audit_exact_members_and_revision(tmp_path):
    from iatonoesis.readmission_decision_transport import audit_snapshot, REVISION
    data = b'{}'
    (tmp_path/'config.json').write_bytes(data)
    oid = hashlib.sha1(b'blob 2\0'+data).hexdigest()
    manifest = dict(revision=REVISION, files=[dict(path='config.json', size=2, oid=oid, lfs=False)])
    result = audit_snapshot(tmp_path, manifest)
    assert result['native_execution'] == 'blocked'
    assert result['files']['config.json']['sha256'] == hashlib.sha256(data).hexdigest()
    with pytest.raises(ValueError):
        audit_snapshot(tmp_path, dict(manifest, revision='main'))
    with pytest.raises(ValueError):
        audit_snapshot(tmp_path, dict(manifest, files=[dict(manifest['files'][0], path='../config.json')]))
    (tmp_path/'extra.py').write_bytes(b'')
    with pytest.raises(ValueError):
        audit_snapshot(tmp_path, manifest)


def test_cli_modes(tmp_path, monkeypatch, capsys):
    import json
    import runpy
    import sys
    from iatonoesis import readmission_decision_transport as module
    model = 'liquid/d1.3-ultra'
    monkeypatch.setattr(sys, 'argv', ['transport', 'plan', model])
    module.main()
    assert len(json.loads(capsys.readouterr().out)['requests']) == 54
    responses = tmp_path/'responses.json'
    responses.write_text(json.dumps(recorded(model)))
    monkeypatch.setattr(sys, 'argv', ['transport', 'replay', model, str(responses)])
    module.main()
    assert json.loads(capsys.readouterr().out)['received'] == 54
    folder = tmp_path/'metadata'
    folder.mkdir()
    (folder/'config.json').write_bytes(b'{}')
    oid = hashlib.sha1(b'blob 2\0{}').hexdigest()
    manifest = tmp_path/'manifest.json'
    manifest.write_text(json.dumps({'revision': module.REVISION, 'files': [dict(path='config.json', size=2, oid=oid, lfs=False)]}))
    monkeypatch.setattr(sys, 'argv', ['transport', 'audit', str(folder), str(manifest)])
    module.main()
    assert json.loads(capsys.readouterr().out)['native_execution'] == 'blocked'
    with pytest.raises(ValueError):
        verify_member(folder/'config.json', 3, oid)
