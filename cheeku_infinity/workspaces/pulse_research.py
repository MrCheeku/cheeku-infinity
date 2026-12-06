"""Bounded local evidence ledger with source and date validation."""
import json
import os
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

MAX_LEDGER_BYTES = 20_000_000
MAX_RECORDS = 100_000
MAX_CLAIM = 5_000
MAX_TITLE = 500
MAX_URL = 4_096


def validate_evidence(claim, source_url, published_on=None, retrieved_on=None, title=""):
    if not isinstance(claim, str) or not claim.strip() or len(claim) > MAX_CLAIM:
        raise ValueError(f"Claim must be non-empty and no longer than {MAX_CLAIM} characters.")
    if not isinstance(title, str) or len(title) > MAX_TITLE:
        raise ValueError(f"Title must be a string of at most {MAX_TITLE} characters.")
    if not isinstance(source_url, str) or len(source_url) > MAX_URL:
        raise ValueError(f"Source URL must be a string of at most {MAX_URL} characters.")
    try:
        url = urlsplit(source_url)
        _ = url.port
    except ValueError as exc:
        raise ValueError("Source URL is malformed.") from exc
    if url.scheme not in {"http", "https"} or not url.hostname or url.username or url.password:
        raise ValueError("Source must be absolute HTTP(S) without credentials.")
    row = {"claim": claim.strip(), "source_url": source_url, "title": title.strip()}
    normalized_dates = {}
    for key, value in (("published_on", published_on), ("retrieved_on", retrieved_on)):
        if value is not None:
            if not isinstance(value, str):
                raise ValueError(f"{key} must be an ISO date.")
            try:
                normalized_dates[key] = date.fromisoformat(value).isoformat()
            except ValueError as exc:
                raise ValueError(f"{key} must be an ISO date.") from exc
            row[key] = normalized_dates[key]
    if ("published_on" in normalized_dates and "retrieved_on" in normalized_dates
            and normalized_dates["published_on"] > normalized_dates["retrieved_on"]):
        raise ValueError("Publication is after retrieval.")
    return row


class EvidenceLedger:
    def __init__(self, path):
        self.path = Path(path).expanduser()

    def list(self):
        if not self.path.exists():
            return []
        if self.path.is_symlink() or not self.path.is_file():
            raise ValueError("Evidence ledger must be a regular file.")
        if self.path.stat().st_size > MAX_LEDGER_BYTES:
            raise ValueError("Evidence ledger exceeds the configured size limit.")
        try:
            rows = json.loads(self.path.read_text(encoding="utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError("Evidence ledger contains invalid JSON.") from exc
        if not isinstance(rows, list) or len(rows) > MAX_RECORDS:
            raise ValueError("Evidence ledger has an invalid record list.")
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("claim"), str) or not isinstance(row.get("source_url"), str):
                raise ValueError("Evidence ledger contains an invalid record.")
        return rows

    def add(self, claim, source_url, published_on=None, retrieved_on=None, title=""):
        row = validate_evidence(claim, source_url, published_on, retrieved_on, title)
        rows = self.list()
        if len(rows) >= MAX_RECORDS:
            raise ValueError(f"Evidence ledger is limited to {MAX_RECORDS} records.")
        if any(old.get("claim", "").casefold() == row["claim"].casefold()
               and old.get("source_url") == source_url for old in rows):
            raise ValueError("Duplicate claim/source pair.")
        row["id"] = f"E{len(rows)+1:04d}"
        rows.append(row)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False) as out:
                temporary = out.name
                json.dump(rows, out, indent=2)
                out.write("\n")
            if self.path.is_symlink():
                raise ValueError("Evidence ledger cannot be a symbolic link.")
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
        return row
