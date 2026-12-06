import json
import pytest

from iatonoesis.lfm_health_jsonl import convert_file


def test_fixture_conversion_writes_distinct_records(tmp_path):
    src, dst = tmp_path / "input.jsonl", tmp_path / "output.jsonl"
    row = {"dataset": "medhallu", "split": "test", "data_class": "synthetic",
           "row": {"id": "q", "Question": "Invented?", "Knowledge": ["fiction"],
                   "Ground Truth": "yes", "Hallucinated Answer": "no"}}
    src.write_text(json.dumps(row) + "\n")
    assert convert_file(src, dst) == 2
    result = [json.loads(line) for line in dst.read_text().splitlines()]
    assert {r["target"] for r in result} == {"grounded", "hallucinated"}
    assert result[0]["group_id"] == result[1]["group_id"]
    with pytest.raises(FileExistsError):
        convert_file(src, dst)


@pytest.mark.parametrize("bad", [
    '{"dataset":"eyeq","dataset":"medhal"}',
    '{"dataset":"eyeq","split":"test","data_class":"restricted","row":{}}',
    '{"dataset":"eyeq","split":"test","data_class":"synthetic","row":{"id":NaN}}',
])
def test_invalid_input_does_not_create_output(tmp_path, bad):
    src, dst = tmp_path / "input.jsonl", tmp_path / "output.jsonl"
    src.write_text(bad + "\n")
    with pytest.raises(ValueError):
        convert_file(src, dst)
    assert not dst.exists()


def test_group_leakage_does_not_create_output(tmp_path):
    src, dst = tmp_path / "input.jsonl", tmp_path / "output.jsonl"
    a = {"dataset": "eyeq", "split": "train", "data_class": "synthetic",
         "row": {"id": "i1", "patient_id": "p", "label": "good"}}
    b = dict(a, split="test", row=dict(a["row"], id="i2"))
    src.write_text("\n".join(map(json.dumps, [a, b])) + "\n")
    with pytest.raises(ValueError, match="group leakage"):
        convert_file(src, dst)
    assert not dst.exists()
