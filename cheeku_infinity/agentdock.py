"""Local, permission-aware registry for coding-agent extension manifests.

PermitDock stores and inspects metadata only. It never imports, executes, or
downloads extension code. Permission grants are recorded as user consent, not
as proof that an extension is safe.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import threading
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
MAX_MANIFEST_BYTES = 256 * 1024
MAX_APPROVALS_BYTES = 4 * 1024 * 1024
MAX_AUDIT_BYTES = 25 * 1024 * 1024
MAX_EXTENSIONS = 100_000
ALLOWED_PERMISSIONS = frozenset(
    {
        "workspace.read",
        "workspace.write",
        "network.access",
        "process.execute",
    }
)
_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{0,62}$")
_VERSION_PATTERN = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")

_REGISTRY_LOCKS: dict[str, threading.RLock] = {}
_REGISTRY_LOCKS_GUARD = threading.Lock()


def _shared_registry_lock(root: Path) -> threading.RLock:
    """Return one process-local lock for every Registry instance using this path."""
    key = str(root.resolve())
    with _REGISTRY_LOCKS_GUARD:
        return _REGISTRY_LOCKS.setdefault(key, threading.RLock())



class ManifestError(ValueError):
    """Raised when an extension manifest is invalid or unreadable."""


@dataclass(frozen=True)
class ExtensionManifest:
    schema_version: int
    id: str
    name: str
    version: str
    description: str
    author: str
    permissions: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation."""
        data = asdict(self)
        data["permissions"] = list(self.permissions)
        return data


def validate_manifest(data: Any) -> ExtensionManifest:
    """Validate untrusted JSON data without importing or executing it."""
    if not isinstance(data, dict):
        raise ManifestError("Manifest must be a JSON object.")

    required = {
        "schema_version",
        "id",
        "name",
        "version",
        "description",
        "author",
        "permissions",
    }
    missing = required - data.keys()
    unknown = data.keys() - required
    if missing:
        raise ManifestError("Missing required fields: " + ", ".join(sorted(missing)))
    if unknown:
        raise ManifestError("Unknown fields: " + ", ".join(sorted(unknown)))

    if type(data["schema_version"]) is not int or data["schema_version"] != SCHEMA_VERSION:
        raise ManifestError(f"Unsupported schema_version; expected {SCHEMA_VERSION}.")

    extension_id = data["id"]
    if not isinstance(extension_id, str) or not _ID_PATTERN.fullmatch(extension_id):
        raise ManifestError("id must be 1-63 lowercase letters, digits, dots, underscores, or hyphens.")

    for field, maximum in (("name", 80), ("description", 500), ("author", 120)):
        value = data[field]
        if (not isinstance(value, str) or not value.strip() or len(value) > maximum
                or any(ord(character) < 32 and character not in "\t" for character in value)):
            raise ManifestError(f"{field} must be a printable non-empty string of at most {maximum} characters.")

    version = data["version"]
    if not isinstance(version, str) or not _VERSION_PATTERN.fullmatch(version):
        raise ManifestError("version must use MAJOR.MINOR.PATCH numeric format.")

    permissions = data["permissions"]
    if not isinstance(permissions, list) or len(permissions) > len(ALLOWED_PERMISSIONS):
        raise ManifestError("permissions must be a JSON array with at most four entries.")
    if any(not isinstance(item, str) for item in permissions):
        raise ManifestError("Every permission must be a string.")
    if len(permissions) != len(set(permissions)):
        raise ManifestError("permissions must not contain duplicates.")
    unknown_permissions = set(permissions) - ALLOWED_PERMISSIONS
    if unknown_permissions:
        raise ManifestError("Unsupported permissions: " + ", ".join(sorted(unknown_permissions)))

    return ExtensionManifest(
        schema_version=SCHEMA_VERSION,
        id=extension_id,
        name=data["name"].strip(),
        version=version,
        description=data["description"].strip(),
        author=data["author"].strip(),
        permissions=tuple(sorted(permissions)),
    )


def load_manifest(path: str | Path) -> ExtensionManifest:
    """Load and validate a UTF-8 JSON manifest with a bounded file size."""
    source = Path(path).expanduser()
    try:
        if source.is_symlink():
            raise ManifestError("Cannot read manifest: symbolic links are not allowed.")
        if not source.exists() or not source.is_file():
            raise ManifestError(f"Cannot read manifest: {source} is not a regular file.")
        size = source.stat().st_size
        if size > MAX_MANIFEST_BYTES:
            raise ManifestError(f"Manifest exceeds the {MAX_MANIFEST_BYTES}-byte size limit.")
        raw = source.read_text(encoding="utf-8")
    except ManifestError:
        raise
    except (OSError, UnicodeError) as exc:
        raise ManifestError(f"Cannot read manifest: {exc}") from exc

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ManifestError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}.") from exc
    return validate_manifest(data)


class Registry:
    """A local manifest store and explicit permission-consent ledger."""

    def __init__(self, root: str | Path | None = None) -> None:
        configured = (
            root
            or os.environ.get("CHEEKU_INFINITY_PERMITDOCK_HOME")
            or os.environ.get("CHEEKU_INFINITY_AGENTDOCK_HOME")
        )
        self.root = (Path(configured).expanduser() if configured else (
            Path.home() / ".cheeku-infinity" / "permitdock"
        )).resolve()
        self.extensions_dir = self.root / "extensions"
        self.approvals_file = self.root / "approvals.json"
        self.audit_file = self.root / "audit.jsonl"
        self._thread_lock = _shared_registry_lock(self.root)

    @contextmanager
    def _registry_lock(self):
        """Serialize registry operations across threads and cooperating processes."""
        self.root.mkdir(parents=True, exist_ok=True)
        lock_path = self.root / ".registry.lock"

        with self._thread_lock:
            if lock_path.is_symlink():
                raise ManifestError("Registry lock file cannot be a symbolic link.")
            flags = os.O_CREAT | os.O_RDWR
            flags |= getattr(os, "O_NOFOLLOW", 0)
            try:
                descriptor = os.open(lock_path, flags, 0o600)
            except OSError as exc:
                raise ManifestError(f"Cannot open registry lock: {exc}") from exc

            with os.fdopen(descriptor, "r+b") as stream:
                if os.name == "nt":
                    import msvcrt

                    stream.seek(0, os.SEEK_END)
                    if stream.tell() == 0:
                        stream.write(b"\0")
                        stream.flush()
                    while True:
                        try:
                            stream.seek(0)
                            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
                            break
                        except OSError:
                            time.sleep(0.05)
                    try:
                        yield
                    finally:
                        stream.seek(0)
                        msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
                    try:
                        yield
                    finally:
                        fcntl.flock(stream.fileno(), fcntl.LOCK_UN)

    def _extension_path(self, extension_id: str) -> Path:
        if not isinstance(extension_id, str) or not _ID_PATTERN.fullmatch(extension_id):
            raise ValueError("Invalid extension ID.")
        self.root.mkdir(parents=True, exist_ok=True)
        self.extensions_dir.mkdir(parents=True, exist_ok=True)
        root = self.root.resolve()
        directory = self.extensions_dir.resolve()
        try:
            directory.relative_to(root)
        except ValueError as exc:
            raise ValueError("Extension directory escapes the registry root.") from exc
        candidate = self.extensions_dir / f"{extension_id}.json"
        if candidate.is_symlink():
            raise ValueError("Extension manifests cannot be symbolic links.")
        target = candidate.resolve()
        if target.parent != directory:
            raise ValueError("Extension path escapes the registry.")
        return target

    @staticmethod
    def _atomic_json(path: Path, data: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary_name = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary:
                temporary_name = temporary.name
                json.dump(data, temporary, indent=2, sort_keys=True)
                temporary.write("\n")
            os.replace(temporary_name, path)
        finally:
            if temporary_name and os.path.exists(temporary_name):
                os.unlink(temporary_name)

    def _read_approvals(self) -> dict[str, list[str]]:
        if not self.approvals_file.exists():
            return {}
        if self.approvals_file.is_symlink() or not self.approvals_file.is_file():
            raise ManifestError("Permission ledger must be a regular non-symlink file.")
        if self.approvals_file.stat().st_size > MAX_APPROVALS_BYTES:
            raise ManifestError("Permission ledger exceeds the configured size limit.")
        try:
            data = json.loads(self.approvals_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ManifestError(f"Cannot read permission ledger: {exc}") from exc
        if (not isinstance(data, dict) or type(data.get("schema_version")) is not int
                or data.get("schema_version") != SCHEMA_VERSION):
            raise ManifestError("Permission ledger has an unsupported or invalid schema.")
        grants = data.get("grants")
        if not isinstance(grants, dict):
            raise ManifestError("Permission ledger grants must be an object.")
        if len(grants) > MAX_EXTENSIONS:
            raise ManifestError(f"Permission ledger exceeds {MAX_EXTENSIONS} extension entries.")
        result: dict[str, list[str]] = {}
        for extension_id, permissions in grants.items():
            if not isinstance(extension_id, str) or not _ID_PATTERN.fullmatch(extension_id):
                raise ManifestError("Permission ledger contains an invalid extension ID.")
            if not isinstance(permissions, list) or any(
                not isinstance(permission, str) or permission not in ALLOWED_PERMISSIONS
                for permission in permissions
            ):
                raise ManifestError(f"Permission ledger entry for {extension_id} is invalid.")
            if len(permissions) != len(set(permissions)):
                raise ManifestError(f"Permission ledger entry for {extension_id} contains duplicates.")
            result[extension_id] = sorted(permissions)
        return result

    def _write_approvals(self, grants: dict[str, list[str]]) -> None:
        self._atomic_json(
            self.approvals_file,
            {"schema_version": SCHEMA_VERSION, "grants": grants},
        )

    def _ensure_audit_capacity(self, line: str) -> None:
        """Ensure one complete audit record fits before changing registry state."""
        self.root.mkdir(parents=True, exist_ok=True)
        if self.audit_file.is_symlink():
            raise ManifestError("Audit log cannot be a symbolic link.")
        if self.audit_file.exists():
            if not self.audit_file.is_file():
                raise ManifestError("Audit log must be a regular file.")
            current_size = self.audit_file.stat().st_size
        else:
            current_size = 0

        if current_size > MAX_AUDIT_BYTES:
            raise ManifestError("Audit log reached its configured size limit.")
        record_size = len(line.encode("utf-8"))
        if current_size + record_size > MAX_AUDIT_BYTES:
            raise ManifestError(
                "Audit log does not have enough capacity for this operation; "
                "registry state was not changed."
            )

    def _prepare_audit_record(
        self, action: str, extension_id: str, permission: str | None = None
    ) -> str:
        """Create an audit line and reserve its required capacity before mutation."""
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="microseconds"),
            "action": action,
            "extension_id": extension_id,
        }
        if permission is not None:
            record["permission"] = permission
        line = json.dumps(record, sort_keys=True) + "\n"
        self._ensure_audit_capacity(line)
        return line

    def _append_audit(self, line: str) -> None:
        """Append a previously prepared audit record after rechecking capacity."""
        self._ensure_audit_capacity(line)
        with self.audit_file.open("a", encoding="utf-8") as stream:
            stream.write(line)

    def add(self, manifest_path: str | Path) -> ExtensionManifest:
        """Validate and register a manifest; does not install or run code."""
        manifest = load_manifest(manifest_path)
        with self._registry_lock():
            target = self._extension_path(manifest.id)
            if target.exists() or target.is_symlink():
                raise FileExistsError(f"Extension {manifest.id} is already registered.")
            audit_line = self._prepare_audit_record("registered", manifest.id)
            self._atomic_json(target, manifest.to_dict())
            self._append_audit(audit_line)
        return manifest

    def _get_unlocked(self, extension_id: str) -> ExtensionManifest:
        """Read a manifest while the caller holds the registry lock."""
        target = self._extension_path(extension_id)
        if target.is_symlink() or not target.is_file():
            raise KeyError(extension_id)
        return load_manifest(target)

    def get(self, extension_id: str) -> ExtensionManifest:
        with self._registry_lock():
            return self._get_unlocked(extension_id)

    def list_extensions(self) -> list[dict[str, Any]]:
        with self._registry_lock():
            grants = self._read_approvals()
            if not self.extensions_dir.exists():
                return []
            try:
                self.extensions_dir.resolve().relative_to(self.root.resolve())
            except ValueError as exc:
                raise ManifestError("Extension directory escapes the registry root.") from exc
            items: list[dict[str, Any]] = []
            for path in sorted(self.extensions_dir.glob("*.json")):
                if path.is_symlink() or not path.is_file():
                    raise ManifestError(f"Invalid manifest entry in registry: {path.name}")
                manifest = load_manifest(path)
                items.append(
                    {
                        **manifest.to_dict(),
                        "granted_permissions": grants.get(manifest.id, []),
                    }
                )
            return items

    def inspect(self, extension_id: str) -> dict[str, Any]:
        with self._registry_lock():
            manifest = self._get_unlocked(extension_id)
            grants = self._read_approvals()
            return {
                **manifest.to_dict(),
                "granted_permissions": grants.get(extension_id, []),
            }

    def grant(self, extension_id: str, permission: str) -> None:
        """Record consent for one permission declared by the extension."""
        with self._registry_lock():
            manifest = self._get_unlocked(extension_id)
            if permission not in ALLOWED_PERMISSIONS:
                raise ValueError(f"Unsupported permission: {permission}")
            if permission not in manifest.permissions:
                raise ValueError(f"{extension_id} did not declare {permission}.")
            grants = self._read_approvals()
            current = set(grants.get(extension_id, []))
            if permission in current:
                return
            audit_line = self._prepare_audit_record("granted", extension_id, permission)
            current.add(permission)
            grants[extension_id] = sorted(current)
            self._write_approvals(grants)
            self._append_audit(audit_line)

    def revoke(self, extension_id: str, permission: str) -> None:
        """Revoke a previously recorded permission grant."""
        with self._registry_lock():
            self._get_unlocked(extension_id)
            grants = self._read_approvals()
            current = set(grants.get(extension_id, []))
            if permission not in current:
                raise KeyError(f"No grant exists for {extension_id}: {permission}")
            audit_line = self._prepare_audit_record("revoked", extension_id, permission)
            current.remove(permission)
            if current:
                grants[extension_id] = sorted(current)
            else:
                grants.pop(extension_id, None)
            self._write_approvals(grants)
            self._append_audit(audit_line)

    def remove(self, extension_id: str) -> None:
        """Remove a manifest and its grants while retaining the audit history."""
        with self._registry_lock():
            target = self._extension_path(extension_id)
            if target.is_symlink() or not target.is_file():
                raise KeyError(extension_id)
            grants = self._read_approvals()
            audit_line = self._prepare_audit_record("removed", extension_id)
            target.unlink()
            grants.pop(extension_id, None)
            self._write_approvals(grants)
            self._append_audit(audit_line)
