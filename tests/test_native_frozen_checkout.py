"""Exercise raw frozen-input identity through real Git checkout conversion."""

import importlib.util
import json
import os
import subprocess

import pytest

from iatonoesis import readmission_native_v1 as native


@pytest.mark.parametrize("include_lf_rules", [False, True], ids=["baseline-crlf", "frozen-lf"])
def test_native_frozen_inputs_in_autocrlf_checkout(tmp_path, include_lf_rules):
    source = tmp_path / "source"
    checkout = tmp_path / "checkout"
    environment = {
        **os.environ,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
    }

    def git(*arguments):
        return subprocess.run(
            ["git", *arguments], check=True, capture_output=True,
            text=True, env=environment,
        ).stdout.strip()

    git("init", "--quiet", str(source))
    git("-C", str(source), "config", "core.autocrlf", "false")
    original = {relative: (native.ROOT / relative).read_bytes()
                for relative in native.FROZEN_FILES}
    for relative in (*native.FROZEN_FILES, native.FROZEN):
        target = source / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((native.ROOT / relative).read_bytes())
    attributes = native.ROOT / ".gitattributes"
    if include_lf_rules and attributes.is_file():
        (source / ".gitattributes").write_bytes(attributes.read_bytes())
    git("-C", str(source), "add", ".")
    git("-C", str(source), "-c", "user.name=Checkout test",
        "-c", "user.email=checkout@example.invalid", "-c", "commit.gpgsign=false",
        "commit", "--quiet", "-m", "Frozen input checkout fixture")
    git("clone", "--quiet", "--no-local", "--config", "core.autocrlf=true",
        str(source), str(checkout))
    assert git("-C", str(checkout), "config", "core.autocrlf") == "true"
    changed = {relative for relative, data in original.items()
               if (checkout / relative).read_bytes() != data}

    spec = importlib.util.spec_from_file_location(
        "checked_out_native_v1", checkout / native.ADAPTER)
    checked_out = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checked_out)
    assert checked_out.ROOT == checkout
    candidates = json.loads((native.ROOT / native.PROTOCOL).read_bytes())["candidates"]
    if include_lf_rules:
        assert changed == set()
        for candidate in candidates:
            model = candidate["candidate_id"]
            assert checked_out.bundle_bytes(checked_out.build_bundle(model)) == (
                native.bundle_bytes(native.build_bundle(model)))
    else:
        assert changed == set(native.FROZEN_FILES)
        with pytest.raises(ValueError, match="^frozen_input_changed$"):
            checked_out.build_bundle(candidates[0]["candidate_id"])
