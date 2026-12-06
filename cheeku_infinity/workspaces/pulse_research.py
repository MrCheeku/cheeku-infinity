"""Local evidence ledger for claims, URLs, and publication/retrieval dates."""
import json
import os
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

def validate_evidence(claim, source_url, published_on=None, retrieved_on=None, title=""):
    if not claim.strip(): raise ValueError("Claim is required.")
    url = urlsplit(source_url)
    if url.scheme not in {"http", "https"} or not url.hostname or url.username or url.password:
        raise ValueError("Source must be absolute HTTP(S) without credentials.")
    row = {"claim": claim.strip(), "source_url": source_url, "title": title.strip()}
    for key, value in (("published_on", published_on), ("retrieved_on", retrieved_on)):
        if value:
            try: row[key] = date.fromisoformat(value).isoformat()
            except (TypeError, ValueError) as exc: raise ValueError(f"{key} must be ISO date.") from exc
    if published_on and retrieved_on and published_on > retrieved_on: raise ValueError("Publication is after retrieval.")
    return row

class EvidenceLedger:
    def __init__(self, path): self.path = Path(path)
    def list(self):
        if not self.path.exists(): return []
        rows = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
            raise ValueError("Evidence ledger is invalid.")
        return rows
    def add(self, claim, source_url, published_on=None, retrieved_on=None, title=""):
        row = validate_evidence(claim, source_url, published_on, retrieved_on, title)
        rows = self.list()
        if any(r.get("claim", "").casefold() == row["claim"].casefold() and r.get("source_url") == source_url for r in rows):
            raise ValueError("Duplicate claim/source pair.")
        row["id"] = f"E{len(rows)+1:04d}"; rows.append(row)
        self.path.parent.mkdir(parents=True, exist_ok=True); temp = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False) as out:
                temp = out.name; json.dump(rows, out, indent=2)
            os.replace(temp, self.path)
        finally:
            if temp and os.path.exists(temp): os.unlink(temp)
        return row
