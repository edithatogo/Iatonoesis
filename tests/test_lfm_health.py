import math
import pytest

from iatonoesis.lfm_health import convert, evaluate, route, validate_partitions


def test_medhal_native_boolean_and_provenance():
    rows = convert("medhal", {"id": "s1", "source": "synthetic", "inner_id": "a",
                              "context": "fiction", "statement": "claim", "label": True},
                   "train", data_class="synthetic")
    assert rows[0]["target"] == "factual"
    assert rows[0]["group_id"] == "synthetic:a"
    assert "target" not in rows[0]["request"]["state"]


def test_medhallu_pairs_are_grouped():
    rows = convert("medhallu", {"id": "q1", "Question": "fiction?",
                   "Knowledge": ["invented"], "Ground Truth": "yes",
                   "Hallucinated Answer": "no"}, "test", data_class="synthetic")
    assert {x["target"] for x in rows} == {"grounded", "hallucinated"}
    assert rows[0]["group_id"] == rows[1]["group_id"]
    assert rows[0]["row_id"] != rows[1]["row_id"]


@pytest.mark.parametrize("dataset,label,expected", [("eyeq", "usable", "usable"),
                                                       ("uwf_iqa", "poor", "poor")])
def test_image_native_labels(dataset, label, expected):
    row, = convert(dataset, {"id": "i", "patient_id": "p", "label": label},
                   "test", data_class="synthetic")
    assert row["target"] == expected
    assert row["media_ref"] == "i"
    assert "image_path" not in row


def test_uwf_no_invented_ordinal_label():
    with pytest.raises(ValueError, match="native label"):
        convert("uwf_iqa", {"id": "i", "patient_id": "p", "label": "usable"},
                "test", data_class="synthetic")


def test_unqualified_data_and_restricted_source_rejected():
    with pytest.raises(ValueError, match="synthetic"):
        convert("medhal", {}, "train", data_class="restricted")
    with pytest.raises(ValueError, match="dataset"):
        convert("mednli", {}, "train", data_class="synthetic")


def test_nonboolean_label_rejected():
    with pytest.raises(ValueError, match="boolean"):
        convert("medhal", {"id": "s", "source": "x", "inner_id": "a",
                           "context": "fiction", "statement": "claim", "label": 1},
                "train", data_class="synthetic")


def test_partition_leakage_rejected():
    a = {"dataset": "eyeq", "row_id": "i", "group_id": "p", "split": "train"}
    b = dict(a, row_id="j", split="test")
    with pytest.raises(ValueError, match="group leakage"):
        validate_partitions([a, b])


def test_duplicate_row_rejected():
    a = {"dataset": "eyeq", "row_id": "i", "group_id": "p", "split": "train"}
    with pytest.raises(ValueError, match="duplicate"):
        validate_partitions([a, a])


def test_known_calibration_and_latency():
    result = evaluate([
        {"target": "a", "probabilities": {"a": .8, "b": .2}, "latency_ms": 10},
        {"target": "b", "probabilities": {"a": .8, "b": .2}, "latency_ms": 30},
    ], ["a", "b"], threshold=.75, severe_labels=["b"])
    assert result["accuracy"] == .5
    assert result["ece"] == pytest.approx(.3)
    assert result["brier"] == pytest.approx(.68)
    assert result["nll"] == pytest.approx(-(math.log(.8) + math.log(.2))/2)
    assert result["latency_p95_ms"] == 30
    assert result["coverage"] == 1
    assert result["severe_false_accepts"] == 1


@pytest.mark.parametrize("probs", [{"a": .9, "b": .9}, {"a": float("nan"), "b": .5},
                                    {"a": True, "b": 0}, {"a": 1, "c": 0}])
def test_bad_probabilities_rejected(probs):
    with pytest.raises(ValueError, match="probabilities"):
        evaluate([{"target": "a", "probabilities": probs, "latency_ms": 1}],
                 ["a", "b"], threshold=.8)


def test_hard_hold_precedes_confidence():
    assert route(.999, .9, admitted=False, calibrated=True, required_review=False) == "abstain"
    assert route(.999, .9, admitted=True, calibrated=False, required_review=False) == "abstain"
    assert route(.999, .9, admitted=True, calibrated=True, required_review=True) == "escalate"
    assert route(.5, .9, admitted=True, calibrated=True, required_review=False) == "escalate"
    assert route(.999, .9, admitted=True, calibrated=True, required_review=False) == "candidate_for_review"
