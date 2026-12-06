"""HTTPS download job queue with local SHA-256 verification (transfer client external)."""
import hashlib
import json
import os
import re
import shutil
import tempfile
import uuid
from pathlib import Path
from urllib.parse import urlsplit

SHA = re.compile(r"^[a-fA-F0-9]{64}$")
MAX_BYTES = 100 * 1024 * 1024

class DownloadQueue:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve(); self.root.mkdir(parents=True, exist_ok=True)
        self.downloads = self.root / "downloads"; self.downloads.mkdir(exist_ok=True)
        self.file = self.root / "queue.json"
    def _read(self):
        if not self.file.exists(): return []
        rows = json.loads(self.file.read_text(encoding="utf-8"))
        if not isinstance(rows, list) or any(not isinstance(x, dict) for x in rows): raise ValueError("Invalid queue.")
        return rows
    def _write(self, rows):
        temp = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.root, delete=False) as out:
                temp = out.name; json.dump(rows, out, indent=2)
            os.replace(temp, self.file)
        finally:
            if temp and os.path.exists(temp): os.unlink(temp)
    def enqueue(self, url, filename, expected_sha256=None):
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Only absolute HTTPS URLs without credentials.")
        if not filename or Path(filename).name != filename or filename in {".",".."}: raise ValueError("Unsafe filename.")
        if expected_sha256 is not None and not SHA.fullmatch(expected_sha256): raise ValueError("Invalid SHA-256.")
        rows = self._read()
        item = {"id": uuid.uuid4().hex, "url": url, "filename": filename,
                "expected_sha256": expected_sha256.lower() if expected_sha256 else None,
                "status": "queued", "sha256": None, "size": None}
        rows.append(item); self._write(rows); return item
    def list(self): return self._read()
    def verify_local_file(self, item_id, source):
        rows = self._read(); item = next((x for x in rows if x.get("id") == item_id), None)
        if item is None: raise KeyError(item_id)
        supplied = Path(source).expanduser()
        if supplied.is_symlink(): raise ValueError("Symlink source rejected.")
        src = supplied.resolve()
        if not src.is_file() or src.stat().st_size > MAX_BYTES: raise ValueError("Invalid or oversized file.")
        digest = hashlib.sha256()
        with src.open("rb") as stream:
            for chunk in iter(lambda: stream.read(65536), b""): digest.update(chunk)
        value = digest.hexdigest()
        if item.get("expected_sha256") and value != item["expected_sha256"]: raise ValueError("SHA-256 mismatch.")
        target = self.downloads / item["filename"]
        if target.exists(): raise FileExistsError(target.name)
        temp = None
        try:
            with src.open("rb") as inp:
                with tempfile.NamedTemporaryFile("wb", dir=self.downloads, delete=False) as out:
                    temp = out.name; shutil.copyfileobj(inp, out)
            os.replace(temp, target)
        finally:
            if temp and os.path.exists(temp): os.unlink(temp)
        item.update({"status":"verified", "sha256":value, "size":src.stat().st_size}); self._write(rows)
        return item
