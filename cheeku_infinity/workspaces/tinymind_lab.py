"""Streaming JSONL dataset validator with bounded memory and error output."""
import json
from dataclasses import dataclass
from pathlib import Path

MAX_ROWS = 1_000_000
MAX_ERRORS = 1_000
MAX_LINE_BYTES = 256_000


@dataclass(frozen=True)
class DatasetReport:
    rows: int
    valid_rows: int
    invalid_rows: int
    duplicate_texts: int
    average_characters: float
    errors: tuple[str, ...]
    errors_truncated: bool = False


def validate_jsonl(path, text_field="text", max_characters=32_000, *,
                   max_rows=MAX_ROWS, max_errors=MAX_ERRORS):
    if not isinstance(text_field, str) or not text_field.strip():
        raise ValueError("text_field must be a non-empty string.")
    if not isinstance(max_characters, int) or isinstance(max_characters, bool) or not 1 <= max_characters <= MAX_LINE_BYTES:
        raise ValueError(f"max_characters must be between 1 and {MAX_LINE_BYTES}.")
    if not isinstance(max_rows, int) or isinstance(max_rows, bool) or not 1 <= max_rows <= MAX_ROWS:
        raise ValueError(f"max_rows must be between 1 and {MAX_ROWS}.")
    if not isinstance(max_errors, int) or isinstance(max_errors, bool) or not 1 <= max_errors <= MAX_ERRORS:
        raise ValueError(f"max_errors must be between 1 and {MAX_ERRORS}.")

    rows = valid = duplicates = total_characters = 0
    errors = []
    errors_truncated = False
    seen = set()

    def add_error(message):
        nonlocal errors_truncated
        if len(errors) < max_errors:
            errors.append(message)
        else:
            errors_truncated = True

    with Path(path).open(encoding="utf-8") as stream:
        for number, raw in enumerate(stream, 1):
            if not raw.strip():
                continue
            rows += 1
            if rows > max_rows:
                raise ValueError(f"Dataset exceeds the {max_rows}-row limit.")
            if len(raw.encode("utf-8")) > MAX_LINE_BYTES:
                add_error(f"line {number}: record exceeds {MAX_LINE_BYTES} bytes")
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError:
                add_error(f"line {number}: invalid JSON")
                continue
            if not isinstance(record, dict):
                add_error(f"line {number}: expected object")
                continue
            text = record.get(text_field)
            if not isinstance(text, str) or not text.strip():
                add_error(f"line {number}: missing text")
                continue
            if len(text) > max_characters:
                add_error(f"line {number}: text too long")
                continue
            valid += 1
            total_characters += len(text)
            normalized = " ".join(text.casefold().split())
            if normalized in seen:
                duplicates += 1
            seen.add(normalized)

    average = round(total_characters / valid, 2) if valid else 0.0
    return DatasetReport(rows, valid, rows - valid, duplicates, average,
                         tuple(errors), errors_truncated)
