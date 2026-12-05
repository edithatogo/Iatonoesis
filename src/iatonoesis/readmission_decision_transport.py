"""Offline B07-J request/replay and pinned Liquid snapshot audit; no inference or network client."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from .readmission_decisions import evaluate, fixture_sha256, generated_cases

MODELS = ('liquid/d1.3-ultra', 'baseten/bison-1')
ENDPOINT = 'https://openrouter.ai/api/alpha/decisions'
REVISION = '8d1a2371d74692795ed438fef5c425f2978c80f0'


def digest(body):
    return hashlib.sha256(json.dumps(body, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def plan(model):
    if model not in MODELS:
        raise ValueError('unsupported model')
    cases = generated_cases()
    requests = []
    for c in cases:
        body = dict(model=model, state=c['state'], questions=c['questions'])
        requests.append(dict(sha256=digest(body), body=body))
    return dict(endpoint=ENDPOINT, fixture_sha256=fixture_sha256(cases), model=model,
                status='dry_run_no_authorization_or_calls', requests=requests)


def replay(model, records):
    expected = {r['sha256'] for r in plan(model)['requests']}
    saved = {}
    for record in records:
        if not isinstance(record, dict) or record.get('model') != model:
            raise ValueError('unexpected model or record')
        key = record.get('request_sha256')
        if not isinstance(key, str) or key not in expected or key in saved:
            raise ValueError('unexpected or duplicate request digest')
        saved[key] = record.get('response')
    def lookup(state, questions):
        return saved.get(digest(dict(model=model, state=state, questions=questions)))
    return dict(evaluate(lookup), model=model, received=len(saved),
                execution_claim='unverified_saved_response_replay_only',
                provider_calls_by_replay=0)


def verify_member(path, size, oid, *, lfs=False):
    """Verify a small Git blob or raw LFS pointer, never deserialize model data."""
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 100000:
        raise ValueError('invalid metadata file')
    data = path.read_bytes()
    blob = b'blob '+str(len(data)).encode()+b'\0'+data
    if hashlib.sha1(blob).hexdigest() != oid:
        raise ValueError('Git blob mismatch')
    if lfs:
        match = re.fullmatch(rb'version https://git-lfs.github.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize ([0-9]+)\n', data)
        if not match or int(match[2]) != size:
            raise ValueError('LFS pointer mismatch')
        return dict(bytes=size, sha256=match[1].decode(), status='pointer_only_weights_not_downloaded')
    if len(data) != size:
        raise ValueError('Git blob size mismatch')
    return dict(bytes=size, sha256=hashlib.sha256(data).hexdigest(), status='metadata_bytes_verified')


def audit_snapshot(directory, manifest):
    if manifest['revision'] != REVISION or directory.is_symlink():
        raise ValueError('unexpected snapshot revision or path')
    members = manifest['files']
    names = {m['path'] for m in members}
    if len(names) != len(members) or any(not n or Path(n).name != n for n in names):
        raise ValueError('invalid manifest')
    if {p.name for p in directory.iterdir()} != names:
        raise ValueError('unexpected snapshot files')
    results = {m['path']: verify_member(directory/m['path'], m['size'], m['oid'], lfs=m['lfs']) for m in members}
    return dict(revision=REVISION, scope='metadata_integrity_only', files=results,
                custom_code_execution=False, weight_bytes_downloaded=False,
                rights_and_code_review='pending', native_execution='blocked')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest='mode', required=True)
    export = modes.add_parser('plan')
    export.add_argument('model', choices=MODELS)
    read = modes.add_parser('replay')
    read.add_argument('model', choices=MODELS)
    read.add_argument('responses', type=Path)
    audit = modes.add_parser('audit')
    audit.add_argument('directory', type=Path)
    audit.add_argument('manifest', type=Path)
    args = p.parse_args()
    if args.mode == 'plan':
        result = plan(args.model)
    elif args.mode == 'replay':
        result = replay(args.model, json.loads(args.responses.read_text()))
    else:
        result = audit_snapshot(args.directory, json.loads(args.manifest.read_text()))
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))


if __name__ == '__main__':
    main()
