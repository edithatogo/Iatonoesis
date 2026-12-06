"""Keep expensive B07 native and external-source work explicitly opt-in."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / ".github" / "workflows"


@pytest.mark.parametrize("name", [
    "readmission-catboost.yml", "readmission-tabicl.yml",
    "readmission-tabpfn.yml", "readmission-source-audit.yml",
    "readmission-d1-source.yml", "readmission-external-audit.yml",
])
def test_b07_native_or_external_source_workflows_are_manual_only(name):
    source = (ROOT / name).read_text(encoding="utf-8")
    # These owned workflow files intentionally use this minimal trigger shape.
    event_block = source.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
    assert event_block == "  workflow_dispatch:"
    assert "\n    if: github.event_name == 'workflow_dispatch'\n" in source
    assert "github.event.pull_request" not in source


def test_normal_ci_still_runs_for_pull_requests():
    source = (ROOT / "ci.yml").read_text(encoding="utf-8")
    assert "\non: [push, pull_request]\n" in source
