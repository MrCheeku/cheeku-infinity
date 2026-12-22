import json
import pytest
from cheeku_infinity.workspaces.tinymind_lab import validate_jsonl

def test_dataset_validator_counts_valid_duplicate_and_invalid_rows(tmp_path):
    path = tmp_path / "data.jsonl"
    rows = [{"text":"Hello"}, {"text":" hello "}, {"text":""}, ["not-object"]]
    path.write_text("\n".join(json.dumps(x) for x in rows) + "\nnot-json\n", encoding="utf-8")
    result = validate_jsonl(path)
    assert (result.rows,result.valid_rows,result.invalid_rows,result.duplicate_texts) == (5,2,3,1)

def test_dataset_validator_empty_data_and_bad_configuration(tmp_path):
    path = tmp_path / "empty.jsonl"
    path.write_text("\n", encoding="utf-8")
    assert validate_jsonl(path).average_characters == 0
    with pytest.raises(ValueError):
        validate_jsonl(path, text_field="")
