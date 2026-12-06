"""JSONL dataset validator for small-model experiments."""
import json
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class DatasetReport:
    rows: int
    valid_rows: int
    invalid_rows: int
    duplicate_texts: int
    average_characters: float
    errors: tuple[str, ...]

def validate_jsonl(path, text_field="text", max_characters=32000):
    if not text_field.strip() or max_characters < 1:
        raise ValueError("Invalid text field or size limit.")
    rows = valid = duplicates = 0
    lengths, errors, seen = [], [], set()
    with Path(path).open(encoding="utf-8") as stream:
        for number, raw in enumerate(stream, 1):
            if not raw.strip(): continue
            rows += 1
            try: record = json.loads(raw)
            except json.JSONDecodeError:
                errors.append(f"line {number}: invalid JSON"); continue
            if not isinstance(record, dict):
                errors.append(f"line {number}: expected object"); continue
            text = record.get(text_field)
            if not isinstance(text, str) or not text.strip():
                errors.append(f"line {number}: missing text"); continue
            if len(text) > max_characters:
                errors.append(f"line {number}: text too long"); continue
            valid += 1; lengths.append(len(text))
            normalized = " ".join(text.casefold().split())
            if normalized in seen: duplicates += 1
            seen.add(normalized)
    average = round(sum(lengths) / len(lengths), 2) if lengths else 0.0
    return DatasetReport(rows, valid, rows-valid, duplicates, average, tuple(errors))
