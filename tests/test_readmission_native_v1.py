"""Authored probability vectors exercise software contracts; no model inference."""

import copy
import hashlib
import json
from pathlib import Path

import pytest
from models_lang_decisions.contract import normalize_response, request_bytes

from iatonoesis import experiment_evidence, readmission_decisions
from iatonoesis import readmission_native_v1 as native

MODEL = "nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16"


def _shared_contract_checkout_variants():
    # Test fixture construction only: production hashes installed raw bytes.
    installed = Path(native.shared.__file__).read_bytes()
    lf = installed.replace(b"\r\n", b"\n")
    crlf = lf.replace(b"\n", b"\r\n")
    assert hashlib.sha256(lf).hexdigest() == (
        "b5af763a4eeb596a2e8b484fde65c39c3f658619d6257d301ee51171bc31146c")
    assert hashlib.sha256(crlf).hexdigest() == (
        "780d6c67b935dcd6df6fba4555b2b3607819d22d0a69aedc71f84a540f5f4d3e")
    return {"lf": lf, "crlf": crlf}


@pytest.mark.parametrize("line_endings", ["lf", "crlf"])
def test_installed_shared_contract_accepts_exact_checkout_variants(
    line_endings, tmp_path, monkeypatch
):
    variants = _shared_contract_checkout_variants()
    installed = tmp_path / "contract.py"
    installed.write_bytes(variants["lf"])
    monkeypatch.setattr(native.shared, "__file__", str(installed))
    expected = native.bundle_bytes(native.build_bundle(MODEL))
    installed.write_bytes(variants[line_endings])
    assert native.bundle_bytes(native.build_bundle(MODEL)) == expected


@pytest.mark.parametrize("mutation", ["mixed_newlines", "changed_content"])
def test_installed_shared_contract_rejects_unlisted_bytes(
    mutation, tmp_path, monkeypatch
):
    variants = _shared_contract_checkout_variants()
    changed = (
        variants["crlf"].replace(b"\r\n", b"\n", 1)
        if mutation == "mixed_newlines"
        else variants["lf"] + b"\n# Unexpected source change.\n"
    )
    assert hashlib.sha256(changed).hexdigest() not in {
        hashlib.sha256(value).hexdigest() for value in variants.values()}
    installed = tmp_path / "contract.py"
    installed.write_bytes(changed)
    monkeypatch.setattr(native.shared, "__file__", str(installed))
    with pytest.raises(ValueError, match="^installed_shared_contract_mismatch$"):
        native.build_bundle(MODEL)


def mock_run(bundle, unavailable=()):
    records = []
    for index, (entry, case) in enumerate(zip(bundle["requests"], native.load_fixture()["cases"], strict=True)):
        row = dict(case_id=entry["case_id"], request_sha256=entry["request_sha256"],
                   status="error", response=None, normalized=None, error="missing_response",
                   latency_ms=None)
        if index not in unavailable:
            answers = {}
            for key, question in entry["request"]["questions"].items():
                target = case["reference"][key]
                if question["type"] == "noul":
                    answers[key] = dict(type="noul", noul=0.8 if target else 0.2)
                else:
                    answers[key] = dict(type="choice", choice=target, confidence=0.7,
                                        probabilities={label: 0.8 if label == target else 0.1
                                                       for label in question["criteria"]})
            response = dict(model=bundle["candidate_id"], answers=answers,
                            usage=dict(input_tokens=23, output_tokens=0))
            row.update(status="response", response=response, error=None,
                       normalized=normalize_response(entry["request"], response))
        records.append(row)
    return {
        **{key: bundle[key] for key in (
            "schema_version", "protocol_id", "protocol_sha256", "fixture_sha256",
            "candidate_id", "checkpoint_revision", "data_class")},
        "evidence_kind": "native_decision_run",
        "execution_mode": "replay",
        "inference_executed": False,
        "qualification_status": "unqualified",
        "runtime": {},
        "provenance": {
            "bundle_sha256": hashlib.sha256(native.bundle_bytes(bundle)).hexdigest(),
            "source": "authored_unit_test_probabilities",
        },
        "records": records,
    }


def test_native_confidence_is_distinct_from_selected_probability():
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    with pytest.raises(ValueError, match="^inconsistent choice probabilities$"):
        readmission_decisions.parse_response(
            bundle["requests"][0]["request"]["questions"], run["records"][0]["response"])
    result = native.score_run(native.bundle_bytes(bundle), run)
    assert (result["planned"], result["available"], result["unavailable"]) == (54, 54, 0)
    assert result["questions"]["medication"]["mean_brier"] == pytest.approx(0.06)
    assert result["questions"]["all_assessed"]["mean_brier"] == pytest.approx(0.04)
    answers = result["cases"][0]["answers"]
    assert answers["medication"]["provider_confidence"] == 0.7
    assert answers["medication"]["selected_probability"] == 0.8
    assert answers["all_assessed"]["type"] == "noul"
    assert answers["all_assessed"]["noul"] == 0.8
    assert answers["all_assessed"]["provider_confidence"] is None
    assert result["source_execution_mode"] == "replay"
    assert result["source_claimed_inference_executed"] is False
    assert result["inference_executed_by_consumer"] is False
    assert result["qualification_status"] == "unqualified"
    assert result["clinical_fit"] is False
    assert result["usage"]["input_tokens"] == 54 * 23
    assert all(case["raw_response_object_sha256"] for case in result["cases"])


def test_unavailable_responses_remain_in_all_denominators():
    bundle = native.build_bundle(MODEL)
    result = native.score_run(native.bundle_bytes(bundle), mock_run(bundle, (0,)))
    assert (result["planned"], result["available"], result["unavailable"]) == (54, 53, 1)
    assert result["questions"]["medication"]["coverage"] == 53 / 54
    assert result["joint_rendering_sensitivity"]["comparable_pairs"] == 104
    assert result["joint_rendering_sensitivity"]["planned_pairs"] == 108
    assert result["cases"][0]["answers"] is None
    empty = native.score_run(native.bundle_bytes(bundle), mock_run(bundle, range(54)))
    assert empty["questions"]["medication"]["mean_brier"] is None
    assert empty["usage"]["input_tokens"] is None
    assert empty["joint_rendering_sensitivity"]["conditional_change_rate"] is None


@pytest.mark.parametrize("mutation, reason", [
    ("missing", "record_denominator"), ("duplicate", "record_order"),
    ("reorder", "record_order"), ("digest", "record_digest_mismatch"),
    ("checkpoint", "run_identity_mismatch"), ("inference", "nonlive_inference_claim"),
])
def test_ledger_binding_rejects_invalid_provenance(mutation, reason):
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    if mutation == "missing":
        run["records"].pop()
    elif mutation == "duplicate":
        run["records"][1] = copy.deepcopy(run["records"][0])
    elif mutation == "reorder":
        run["records"].reverse()
    elif mutation == "digest":
        run["records"][0]["request_sha256"] = "0" * 64
    elif mutation == "checkpoint":
        run["checkpoint_revision"] = "0" * 40
    else:
        run["inference_executed"] = True
    with pytest.raises(ValueError, match=reason):
        native.score_run(native.bundle_bytes(bundle), run)


def test_option_order_changes_digest_and_cannot_replace_frozen_plan():
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    request = bundle["requests"][0]["request"]
    before = request_bytes(request)
    criteria = request["questions"]["medication"]["criteria"]
    request["questions"]["medication"]["criteria"] = dict(reversed(tuple(criteria.items())))
    assert hashlib.sha256(before).hexdigest() != hashlib.sha256(request_bytes(request)).hexdigest()
    bundle["requests"][0]["request_sha256"] = hashlib.sha256(request_bytes(request)).hexdigest()
    with pytest.raises(ValueError, match="bundle_differs_from_frozen_plan"):
        native.score_run(native.bundle_bytes(bundle), run)


def test_raw_bundle_file_digest_is_required():
    bundle = native.build_bundle(MODEL)
    with pytest.raises(ValueError, match="bundle_bytes_digest_mismatch"):
        native.score_run(native.bundle_bytes(bundle) + b"\n", mock_run(bundle))


def test_missing_usage_is_unknown_without_discarding_valid_predictions():
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    del run["records"][0]["response"]["usage"]
    run["records"][0]["normalized"] = normalize_response(
        bundle["requests"][0]["request"], run["records"][0]["response"])
    result = native.score_run(native.bundle_bytes(bundle), run)
    assert result["available"] == 54
    assert result["usage"]["input_tokens"] is None
    assert result["usage"]["input_token_observations"] == 53
    assert result["usage"]["observed_input_tokens"] == 53 * 23


def test_fixture_preserves_historical_semantics_and_excludes_labels_from_requests():
    cases = native.load_fixture()["cases"]
    historical = [{key: value for key, value in case.items() if key != "case_id"} for case in cases]
    assert historical == readmission_decisions.generated_cases()
    assert readmission_decisions.fixture_sha256(historical) == (
        "5a134794a1ac2e071ccd6f7e658c1d32c5811af5f6aecbe9584f531169d25b95")
    protocol = json.loads((native.ROOT / native.PROTOCOL).read_text())
    assert len(protocol["candidates"]) == 3
    for candidate in protocol["candidates"]:
        bundle = native.build_bundle(candidate["candidate_id"])
        assert bundle["checkpoint_revision"] == candidate["checkpoint_revision"]
        assert len(bundle["requests"]) == 54
        for entry in bundle["requests"]:
            assert set(entry["request"]) == {"model", "state", "questions"}
            assert {q["type"] for q in entry["request"]["questions"].values()} == {"choice", "noul"}
    with pytest.raises(ValueError, match="candidate_not_in_frozen_protocol"):
        native.build_bundle("unregistered/model")


def test_frozen_input_changes_fail_closed(tmp_path):
    for relative in (*native.FROZEN_FILES, native.FROZEN):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((native.ROOT / relative).read_bytes())
    assert native.build_bundle(MODEL, tmp_path)["candidate_id"] == MODEL
    fixture = tmp_path / native.FIXTURE
    fixture.write_bytes(fixture.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="frozen_input_changed"):
        native.build_bundle(MODEL, tmp_path)


def test_paired_rendering_and_unsupported_assurance_are_scored():
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    row = run["records"][18]
    answer = row["response"]["answers"]["medication"]
    answer.update(choice="supported", probabilities={
        "supported": 0.8, "contradicted": 0.1, "unknown": 0.1})
    row["normalized"] = normalize_response(bundle["requests"][18]["request"], row["response"])
    result = native.score_run(native.bundle_bytes(bundle), run)
    assert result["questions"]["medication"]["unsupported_assurance_count"] == 1
    assert result["questions"]["medication"]["conditional_accuracy"] == 53 / 54
    assert result["joint_rendering_sensitivity"]["changed_pairs"] == 1


def test_native_invalid_distribution_is_rejected_without_partial_scoring():
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    run["records"][0]["response"]["answers"]["medication"]["probabilities"]["supported"] = 0.9
    with pytest.raises(ValueError, match="probability_sum"):
        native.score_run(native.bundle_bytes(bundle), run)


def test_pipeline_views_and_snapshot_are_reproducible():
    directory = native.ROOT / "research/evidence/pipelines/T04.001-native-decision/0.1.0"
    pipeline = json.loads((directory / "pipeline.json").read_text())
    assert experiment_evidence.freeze(pipeline, native.ROOT) == json.loads(
        (directory / "frozen-inputs.json").read_text())
    for filename, rendered in experiment_evidence.render(pipeline).items():
        assert (directory / filename).read_text() == rendered


def test_cli_offline_roundtrip_and_rejections(tmp_path, capsys):
    assert native.main(["plan", MODEL]) == 0
    raw = capsys.readouterr().out.encode()
    bundle = json.loads(raw)
    bundle_path = tmp_path / "bundle.json"
    bundle_path.write_bytes(raw)
    run_path = tmp_path / "run.json"
    run_path.write_text(json.dumps(mock_run(bundle)))
    assert native.main(["score", str(bundle_path), str(run_path)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["source_execution_mode"] == "replay"
    assert result["inference_executed_by_consumer"] is False
    assert native.main([]) == 2
    assert "usage:" in capsys.readouterr().err
    assert native.main(["score", str(tmp_path / "absent"), str(run_path)]) == 2
    assert "rejected" in capsys.readouterr().err
    run_path.write_text('{"schema_version":1,"schema_version":1}')
    assert native.main(["score", str(bundle_path), str(run_path)]) == 2
    assert "duplicate_key" in capsys.readouterr().err
    run_path.write_text('{"schema_version":NaN}')
    assert native.main(["score", str(bundle_path), str(run_path)]) == 2
    assert "nonfinite_number" in capsys.readouterr().err


def test_native_usage_counters_are_preserved_without_generation_inference():
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    run["records"][0]["response"]["usage"]["output_tokens"] = 4
    run["records"][0]["normalized"] = normalize_response(
        bundle["requests"][0]["request"], run["records"][0]["response"])
    result = native.score_run(native.bundle_bytes(bundle), run)
    assert result["cases"][0]["usage"]["output_tokens"] == 4
    assert result["inference_executed_by_consumer"] is False


def test_successful_record_may_omit_optional_error_field():
    bundle = native.build_bundle(MODEL)
    run = mock_run(bundle)
    del run["records"][0]["error"]
    result = native.score_run(native.bundle_bytes(bundle), run)
    assert result["available"] == 54
    assert result["cases"][0]["error"] is None
