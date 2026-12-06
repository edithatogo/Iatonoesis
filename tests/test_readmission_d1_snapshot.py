import hashlib
import json

import pytest

from iatonoesis import readmission_d1_snapshot as m


def git_pin(data):
    return len(data), hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def fixture(tmp_path, monkeypatch):
    root = tmp_path/'snapshot'
    root.mkdir()
    code = b'raise RuntimeError("must never execute")\n'
    weights = b'example binary data'
    (root/'code.py').write_bytes(code)
    (root/'model.safetensors').write_bytes(weights)
    manifest = dict(repo=m.REPO, revision=m.REVISION, files=[
        dict(path='code.py', size=len(code), oid=git_pin(code)[1], lfs=False),
        dict(path='model.safetensors', size=len(weights), oid='0'*40, lfs=True)])
    receipt = dict(revision=m.REVISION, status='metadata_preflight_passed',
                   pointers={'model.safetensors': dict(bytes=len(weights), sha256=hashlib.sha256(weights).hexdigest())})
    paths = [tmp_path/'manifest.json', tmp_path/'receipt.json']
    for path, value, pin in zip(paths, (manifest, receipt), ('MANIFEST_PIN', 'RECEIPT_PIN'), strict=True):
        path.write_text(json.dumps(value))
        monkeypatch.setattr(m, pin, git_pin(path.read_bytes()))
    return root, *paths


def test_verifies_bytes_without_executing_or_admitting(tmp_path, monkeypatch):
    args = fixture(tmp_path, monkeypatch)
    r = m.audit_full_snapshot(*args)
    assert r['status'] == 'full_snapshot_integrity_verified'
    assert r['verified_files'] == 2 and r['verified_large_files'] == 1
    assert r['native_execution'] == 'blocked' and not r['custom_code_execution']
    assert r['files']['model.safetensors']['bytes'] == len(b'example binary data')
    assert r['qualification'] == 'not_admitted'


@pytest.mark.parametrize('problem', ['pointer','wrong_bytes','wrong_code','extra','missing','symlink','manifest_tamper','receipt_tamper'])
def test_rejects_inexact_snapshot(tmp_path, monkeypatch, problem):
    root, manifest, receipt = fixture(tmp_path, monkeypatch)
    file = root/'model.safetensors'
    if problem == 'pointer':
        file.write_bytes(b'version https://git-lfs.github.com/spec/v1\n')
    elif problem == 'wrong_bytes':
        file.write_bytes(b'x'*file.stat().st_size)
    elif problem == 'wrong_code':
        (root/'code.py').write_bytes(b'changed')
    elif problem == 'extra':
        (root/'extra.py').write_bytes(b'')
    elif problem == 'missing':
        file.unlink()
    elif problem == 'symlink':
        file.rename(tmp_path/'actual')
        file.symlink_to(tmp_path/'actual')
    elif problem == 'manifest_tamper':
        manifest.write_text('{}')
    else:
        receipt.write_text('{}')
    with pytest.raises(ValueError):
        m.audit_full_snapshot(root, manifest, receipt)


def test_cli_keeps_failure_and_success_receipts(tmp_path, monkeypatch):
    import sys
    root, manifest, receipt = fixture(tmp_path, monkeypatch)
    out = tmp_path/'output.json'
    monkeypatch.setattr(sys, 'argv', ['audit', str(root), str(manifest), str(receipt), str(out)])
    m.main()
    assert json.loads(out.read_text())['status'] == 'full_snapshot_integrity_verified'
    (root/'model.safetensors').unlink()
    with pytest.raises(SystemExit) as exc:
        m.main()
    assert exc.value.code == 1
    assert json.loads(out.read_text())['status'] == 'failed_snapshot_integrity'
