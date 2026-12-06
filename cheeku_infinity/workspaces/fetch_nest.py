"""HTTPS download job queue with bounded metadata and SHA-256 local verification.

The module does not perform network transfers. A separate, reviewed transfer
client must fetch a queued URL and provide the resulting local file.
"""
import hashlib
import ipaddress
import json
import os
import re
import shutil
import tempfile
import uuid
from pathlib import Path
from urllib.parse import urlsplit

SHA = re.compile(r"^[a-fA-F0-9]{64}$")
HOST_LABEL = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
FILENAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]{0,127}$")
MAX_BYTES = 100 * 1024 * 1024
MAX_JOBS = 10_000
MAX_QUEUE_BYTES = 8_000_000
_RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def _validate_url(url):
    if not isinstance(url, str) or len(url) > 4096 or any(ord(c) < 32 for c in url):
        raise ValueError("URL must be a bounded printable HTTPS URL.")
    try:
        parsed = urlsplit(url)
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("URL is malformed.") from exc
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only absolute HTTPS URLs without credentials are accepted.")
    host = parsed.hostname.rstrip(".").lower()
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        labels = host.split(".")
        if (host == "localhost" or host.endswith((".local", ".internal", ".localhost"))
                or len(labels) < 2 or any(not HOST_LABEL.fullmatch(label) for label in labels)):
            raise ValueError("URL hostname must be a public-looking DNS name or public IP.")
    else:
        if (address.is_private or address.is_loopback or address.is_link_local
                or address.is_multicast or address.is_reserved or address.is_unspecified):
            raise ValueError("Private, local, reserved, and non-routable IP addresses are not allowed.")


def _validate_filename(filename):
    if (not isinstance(filename, str) or not FILENAME.fullmatch(filename)
            or filename.endswith((".", " ")) or filename.split(".", 1)[0].upper() in _RESERVED_NAMES):
        raise ValueError("Filename must be a safe single path component.")
    return filename


class DownloadQueue:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        if self.root.is_symlink() or not self.root.is_dir():
            raise ValueError("Queue root must be a regular directory.")
        self.downloads = self.root / "downloads"
        if self.downloads.is_symlink():
            raise ValueError("Downloads directory cannot be a symbolic link.")
        self.downloads.mkdir(exist_ok=True)
        if self.downloads.resolve().parent != self.root:
            raise ValueError("Downloads directory must remain inside the queue root.")
        self.file = self.root / "queue.json"

    def _read(self):
        if not self.file.exists():
            return []
        if self.file.is_symlink() or not self.file.is_file():
            raise ValueError("Queue path must be a regular file.")
        if self.file.stat().st_size > MAX_QUEUE_BYTES:
            raise ValueError("Queue file exceeds the configured size limit.")
        try:
            rows = json.loads(self.file.read_text(encoding="utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError("Queue file contains invalid JSON.") from exc
        if not isinstance(rows, list) or len(rows) > MAX_JOBS:
            raise ValueError("Queue must be a list with at most 10,000 jobs.")
        seen = set()
        for item in rows:
            if not isinstance(item, dict):
                raise ValueError("Queue contains an invalid job.")
            _validate_url(item.get("url"))
            _validate_filename(item.get("filename"))
            if not isinstance(item.get("id"), str) or item["id"] in seen:
                raise ValueError("Queue contains an invalid or duplicate job ID.")
            seen.add(item["id"])
            expected = item.get("expected_sha256")
            if expected is not None and (not isinstance(expected, str) or not SHA.fullmatch(expected)):
                raise ValueError("Queue contains an invalid SHA-256 value.")
        return rows

    def _write(self, rows):
        if self.file.is_symlink():
            raise ValueError("Queue path cannot be a symbolic link.")
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.root, delete=False) as stream:
                temporary = stream.name
                json.dump(rows, stream, indent=2)
                stream.write("\n")
            if Path(temporary).stat().st_size > MAX_QUEUE_BYTES:
                raise ValueError("Queue metadata exceeds the configured size limit.")
            os.replace(temporary, self.file)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)

    def enqueue(self, url, filename, expected_sha256=None):
        _validate_url(url)
        _validate_filename(filename)
        if expected_sha256 is not None and (not isinstance(expected_sha256, str) or not SHA.fullmatch(expected_sha256)):
            raise ValueError("Expected SHA-256 must be 64 hexadecimal characters.")
        rows = self._read()
        if len(rows) >= MAX_JOBS:
            raise ValueError(f"Queue is limited to {MAX_JOBS} jobs.")
        item = {
            "id": uuid.uuid4().hex, "url": url, "filename": filename,
            "expected_sha256": expected_sha256.lower() if expected_sha256 else None,
            "status": "queued", "sha256": None, "size": None,
        }
        rows.append(item)
        self._write(rows)
        return item

    def list(self):
        return self._read()

    def verify_local_file(self, item_id, source):
        rows = self._read()
        item = next((row for row in rows if row.get("id") == item_id), None)
        if item is None:
            raise KeyError(item_id)
        supplied = Path(source).expanduser()
        if supplied.is_symlink():
            raise ValueError("Symbolic-link source files are not accepted.")
        source_path = supplied.resolve()
        if not source_path.is_file() or source_path.stat().st_size > MAX_BYTES:
            raise ValueError("Source must be a regular file smaller than 100 MiB.")
        digest = hashlib.sha256()
        with source_path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(65_536), b""):
                digest.update(chunk)
        actual = digest.hexdigest()
        if item.get("expected_sha256") and actual != item["expected_sha256"]:
            raise ValueError("SHA-256 mismatch; file not imported.")
        target = self.downloads / item["filename"]
        if target.is_symlink():
            raise ValueError("Download destination cannot be a symbolic link.")
        if target.exists():
            raise FileExistsError(target.name)
        temporary = None
        try:
            with source_path.open("rb") as source_stream:
                with tempfile.NamedTemporaryFile("wb", dir=self.downloads, delete=False) as target_stream:
                    temporary = target_stream.name
                    shutil.copyfileobj(source_stream, target_stream)
            try:
                os.link(temporary, target)
            except FileExistsError:
                raise FileExistsError(target.name) from None
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
        item.update({"status": "verified", "sha256": actual, "size": source_path.stat().st_size})
        self._write(rows)
        return item
