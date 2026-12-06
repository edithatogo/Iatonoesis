"""Model-free synthetic LFM research scaffold; not a clinical or vendor trainer API."""

import math

SPLITS = {"train", "calibration", "test"}
LABELS = {
    "medhal": ("factual", "non_factual"),
    "medhallu": ("grounded", "hallucinated"),
    "eyeq": ("good", "usable", "reject"),
    "uwf_iqa": ("good", "poor"),
}


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("required nonempty text")
    return value


def _row(dataset, row_id, group_id, split, state, target, media_ref=None):
    labels = LABELS[dataset]
    if target not in labels:
        raise ValueError("unexpected native label")
    instructions = {
        "medhal": "Assess whether the statement is factual given the context.",
        "medhallu": "Assess whether the answer is grounded in the supplied evidence.",
        "eyeq": "Assess fundus image acquisition quality.",
        "uwf_iqa": "Assess overall ultrawidefield fundus image quality.",
    }
    descriptions = {
        "factual": "Factual statement", "non_factual": "Non-factual statement",
        "grounded": "Grounded answer", "hallucinated": "Hallucinated answer",
        "good": "Good quality", "usable": "Usable quality",
        "reject": "Reject quality", "poor": "Poor quality",
    }
    result = {
        "schema_version": "0.1.0", "data_class": "synthetic",
        "dataset": dataset, "row_id": row_id, "group_id": group_id,
        "split": split, "target": target,
        "request": {"state": state, "questions": {"decision": {
            "type": "choice", "instructions": instructions[dataset],
            "criteria": {label: descriptions[label] for label in labels}}}},
    }
    if media_ref is not None:
        result["media_ref"] = media_ref
    return result


def convert(dataset, row, split, *, data_class):
    """Convert explicit synthetic row mappings to portable state/questions/targets.

    Media refs are opaque fixture IDs, never paths or image bytes. Actual source
    acquisition, rights, raw image joins and trainer-specific conversion are held.
    """
    if data_class != "synthetic":
        raise ValueError("synthetic inputs only")
    if dataset not in LABELS or split not in SPLITS:
        raise ValueError("unsupported dataset or split")
    row_id = _text(row["id"])
    if dataset == "medhal":
        if type(row["label"]) is not bool:
            raise ValueError("expected native boolean label")
        return [_row(dataset, row_id, _text(row["source"]) + ":" + _text(row["inner_id"]),
                     split, {"context": _text(row["context"]),
                             "statement": _text(row["statement"])},
                     "factual" if row["label"] else "non_factual")]
    if dataset == "medhallu":
        knowledge = row["Knowledge"]
        if not isinstance(knowledge, list) or not knowledge:
            raise ValueError("knowledge must be a nonempty list")
        state = {"question": _text(row["Question"]),
                 "evidence": [_text(k) for k in knowledge]}
        return [_row(dataset, row_id + ":" + target, row_id, split,
                     dict(state, answer=_text(row[field])), target)
                for field, target in (("Ground Truth", "grounded"),
                                      ("Hallucinated Answer", "hallucinated"))]
    group = _text(row["patient_id"])
    if split != "test" and dataset == "uwf_iqa":
        raise ValueError("UWF external test only")
    return [_row(dataset, row_id, group, split, None, row["label"], row_id)]


def validate_partitions(rows):
    """Reject within-source duplicate rows and group leakage; cross-source audit separate."""
    ids, groups = set(), {}
    for row in rows:
        dataset, row_id, group, split = (row[k] for k in
                                         ("dataset", "row_id", "group_id", "split"))
        if dataset not in LABELS or split not in SPLITS:
            raise ValueError("unsupported dataset or split")
        key = dataset, _text(row_id)
        if key in ids:
            raise ValueError("duplicate row")
        ids.add(key)
        key = dataset, _text(group)
        if groups.setdefault(key, split) != split:
            raise ValueError("group leakage")


def _prob(value):
    return type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 1


def route(confidence, threshold, *, admitted, calibrated, required_review):
    """Research outcome only. Trusted broker must supply admission independently."""
    if admitted is not True or calibrated is not True:
        return "abstain"
    if not _prob(confidence) or not _prob(threshold):
        return "abstain"
    if required_review is not False or confidence < threshold:
        return "escalate"
    return "candidate_for_review"


def _ece(points, bins):
    result = 0.0
    for index in range(bins):
        bucket = [(p, y) for p, y in points if min(int(p * bins), bins - 1) == index]
        if bucket:
            result += abs(sum(p - y for p, y in bucket)) / len(points)
    return result


def evaluate(rows, labels, *, threshold, bins=10, severe_labels=()):
    """Metrics on supplied predictions, not model inference or fitted calibration."""
    rows, labels = list(rows), tuple(labels)
    if not rows or len(labels) < 2 or len(set(labels)) != len(labels):
        raise ValueError("nonempty rows and unique labels required")
    if not _prob(threshold) or type(bins) is not int or not 1 <= bins <= 100:
        raise ValueError("invalid metric configuration")
    if not set(severe_labels) <= set(labels):
        raise ValueError("unknown severe label")
    points, times, accepted = [], [], []
    class_points = {label: [] for label in labels}
    matrix = {label: dict.fromkeys(labels, 0) for label in labels}
    brier = nll = 0.0
    severe_false_accepts = 0
    for row in rows:
        target, probs, latency = row["target"], row["probabilities"], row["latency_ms"]
        if target not in labels or not isinstance(probs, dict) or set(probs) != set(labels):
            raise ValueError("invalid probabilities or target")
        if not all(_prob(p) for p in probs.values()) or abs(sum(probs.values()) - 1) > 1e-6:
            raise ValueError("invalid probabilities")
        if type(latency) not in (float, int) or not math.isfinite(latency) or latency < 0:
            raise ValueError("invalid latency")
        prediction = max(labels, key=probs.__getitem__)
        confidence, correct = probs[prediction], prediction == target
        matrix[target][prediction] += 1
        points.append((confidence, correct))
        times.append(latency)
        for label in labels:
            class_points[label].append((probs[label], label == target))
            brier += (probs[label] - (label == target)) ** 2
        nll -= math.log(max(probs[target], 1e-15))
        if confidence >= threshold and sum(p == confidence for p in probs.values()) == 1:
            accepted.append(correct)
            if target in severe_labels and not correct:
                severe_false_accepts += 1
    n = len(rows)
    f1 = []
    for label in labels:
        tp = matrix[label][label]
        denominator = sum(matrix[label].values()) + sum(matrix[t][label] for t in labels)
        f1.append(2 * tp / denominator if denominator else 0)
    times.sort()
    return {"n": n, "accuracy": sum(y for _, y in points) / n,
            "macro_f1": sum(f1) / len(f1), "confusion": matrix,
            "ece": _ece(points, bins), "classwise_ece": {k: _ece(v, bins) for k, v in class_points.items()},
            "ece_bins": bins, "brier": brier / n, "nll": nll / n,
            "coverage": len(accepted) / n,
            "selective_risk": 1 - sum(accepted) / len(accepted) if accepted else None,
            "severe_false_accepts": severe_false_accepts,
            "latency_p50_ms": times[math.ceil(.5 * n) - 1],
            "latency_p95_ms": times[math.ceil(.95 * n) - 1],
            "threshold": threshold, "scope": "research_metrics_only"}
