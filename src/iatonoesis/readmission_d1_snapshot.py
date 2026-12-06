"""Verify a local full d1-2B snapshot without importing or executing its code."""
import argparse
import json
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .dataset_audit import verify_bytes
from .readmission_decision_transport import REVISION, verify_member

REPO = 'LiquidAI/d1-2B'
MANIFEST_PIN = (5410, '5defc445519c41773a7946cdae97837013968241')
RECEIPT_PIN = (1313, '838aecda0e5d7dca8b0af52ba0ac019796b6d4fb')
PACKAGES = ('transformers', 'torch', 'torchvision', 'pillow', 'safetensors', 'tokenizers', 'huggingface-hub', 'numpy')


def runtime_inventory():
    installed = {}
    for name in PACKAGES:
        try:
            installed[name] = version(name)
        except PackageNotFoundError:
            installed[name] = None
    return installed


def audit_full_snapshot(directory, manifest_path, metadata_path):
    # Bind the supplied evidence files to the already verified repository revisions.
    verify_member(manifest_path, *MANIFEST_PIN)
    verify_member(metadata_path, *RECEIPT_PIN)
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    receipt = json.loads(metadata_path.read_text(encoding='utf-8'))
    if (manifest['repo'] != REPO or manifest['revision'] != REVISION
            or receipt['revision'] != REVISION or receipt['status'] != 'metadata_preflight_passed'):
        raise ValueError('unexpected source evidence')
    members = manifest['files']
    names = {m['path'] for m in members}
    pointers = receipt['pointers']
    if (len(names) != len(members) or any(not n or Path(n).name != n or n in ('.', '..') for n in names)
            or set(pointers) != {m['path'] for m in members if m['lfs']}
            or directory.is_symlink() or not directory.is_dir()
            or {p.name for p in directory.iterdir()} != names):
        raise ValueError('unexpected snapshot inventory')
    results = {}
    for m in members:
        name = m['path']
        path = directory/name
        if path.is_symlink() or not path.is_file() or path.stat().st_size != m['size']:
            raise ValueError('invalid snapshot member or size')
        if m['lfs']:
            pointer = pointers[name]
            if pointer['bytes'] != m['size']:
                raise ValueError('inconsistent pointer size')
            results[name] = dict(verify_bytes(path, pointer['bytes'], pointer['sha256']),
                                 status='full_lfs_bytes_verified')
        else:
            results[name] = verify_member(path, m['size'], m['oid'])
    return dict(schema_version='0.1.0', repo=REPO, revision=REVISION,
                status='full_snapshot_integrity_verified', files=results,
                verified_files=len(results), verified_large_files=len(pointers),
                runtime_inventory=runtime_inventory(), custom_code_execution=False,
                native_execution='blocked', qualification='not_admitted',
                limitation='Integrity and installed-version inventory only; not security, dependency, rights or resource approval.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('metadata_receipt', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = audit_full_snapshot(args.snapshot, args.manifest, args.metadata_receipt)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result = dict(repo=REPO, revision=REVISION, status='failed_snapshot_integrity',
                      error_type=type(exc).__name__, native_execution='blocked',
                      qualification='not_admitted', custom_code_execution=False)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    if result['status'] == 'failed_snapshot_integrity':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
