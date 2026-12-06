"""Local, permission-aware registry for coding-agent extension manifests.

AgentDock stores and inspects metadata only. It never imports, executes, or
downloads extension code. Permission grants are recorded as user consent, not
as proof that an extension is safe.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
MAX_MANIFEST_BYTES = 256 * 1024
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

    if data["schema_version"] != SCHEMA_VERSION:
        raise ManifestError(f"Unsupported schema_version; expected {SCHEMA_VERSION}.")

    extension_id = data["id"]
    if not isinstance(extension_id, str) or not _ID_PATTERN.fullmatch(extension_id):
        raise ManifestError("id must be 1-63 lowercase letters, digits, dots, underscores, or hyphens.")

    for field, maximum in (("name", 80), ("description", 500), ("author", 120)):
        value = data[field]
        if not isinstance(value, str) or not value.strip() or len(value) > maximum:
            raise ManifestError(f"{field} must be a non-empty string of at most {maximum} characters.")

    version = data["version"]
    if not isinstance(version, str) or not _VERSION_PATTERN.fullmatch(version):
        raise ManifestError("version must use MAJOR.MINOR.PATCH numeric format.")

    permissions = data["permissions"]
    if not isinstance(permissions, list):
        raise ManifestError("permissions must be a JSON array.")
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
    source = Path(path)
    try:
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
        configured = root or os.environ.get("CHEEKU_INFINITY_AGENTDOCK_HOME")
        self.root = Path(configured).expanduser() if configured else (
            Path.home() / ".cheeku-infinity" / "agentdock"
        )
        self.extensions_dir = self.root / "extensions"
        self.approvals_file = self.root / "approvals.json"
        self.audit_file = self.root / "audit.jsonl"

    def _extension_path(self, extension_id: str) -> Path:
        if not isinstance(extension_id, str) or not _ID_PATTERN.fullmatch(extension_id):
            raise ValueError("Invalid extension ID.")
        self.extensions_dir.mkdir(parents=True, exist_ok=True)
        directory = self.extensions_dir.resolve()
        target = (self.extensions_dir / f"{extension_id}.json").resolve()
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
        try:
            data = json.loads(self.approvals_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ManifestError(f"Cannot read permission ledger: {exc}") from exc
        if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
            raise ManifestError("Permission ledger has an unsupported or invalid schema.")
        grants = data.get("grants")
        if not isinstance(grants, dict):
            raise ManifestError("Permission ledger grants must be an object.")
        result: dict[str, list[str]] = {}
        for extension_id, permissions in grants.items():
            if not isinstance(extension_id, str) or not _ID_PATTERN.fullmatch(extension_id):
                raise ManifestError("Permission ledger contains an invalid extension ID.")
            if not isinstance(permissions, list) or any(
                not isinstance(permission, str) or permission not in ALLOWED_PERMISSIONS
                for permission in permissions
            ):
                raise ManifestError(f"Permission ledger entry for {extension_id} is invalid.")
            result[extension_id] = sorted(set(permissions))
        return result

    def _write_approvals(self, grants: dict[str, list[str]]) -> None:
        self._atomic_json(
            self.approvals_file,
            {"schema_version": SCHEMA_VERSION, "grants": grants},
        )

    def _append_audit(self, action: str, extension_id: str, permission: str | None = None) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "extension_id": extension_id,
        }
        if permission is not None:
            record["permission"] = permission
        self.root.mkdir(parents=True, exist_ok=True)
        with self.audit_file.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, sort_keys=True) + "\n")

    def add(self, manifest_path: str | Path) -> ExtensionManifest:
        """Validate and register a manifest; does not install or run code."""
        manifest = load_manifest(manifest_path)
        target = self._extension_path(manifest.id)
        if target.exists():
            raise FileExistsError(f"Extension {manifest.id} is already registered.")
        self._atomic_json(target, manifest.to_dict())
        self._append_audit("registered", manifest.id)
        return manifest

    def get(self, extension_id: str) -> ExtensionManifest:
        target = self._extension_path(extension_id)
        if not target.is_file():
            raise KeyError(extension_id)
        return load_manifest(target)

    def list_extensions(self) -> list[dict[str, Any]]:
        grants = self._read_approvals()
        if not self.extensions_dir.exists():
            return []
        items: list[dict[str, Any]] = []
        for path in sorted(self.extensions_dir.glob("*.json")):
            manifest = load_manifest(path)
            items.append(
                {
                    **manifest.to_dict(),
                    "granted_permissions": grants.get(manifest.id, []),
                }
            )
        return items

    def inspect(self, extension_id: str) -> dict[str, Any]:
        manifest = self.get(extension_id)
        grants = self._read_approvals()
        return {
            **manifest.to_dict(),
            "granted_permissions": grants.get(extension_id, []),
        }

    def grant(self, extension_id: str, permission: str) -> None:
        """Record consent for one permission declared by the extension."""
        manifest = self.get(extension_id)
        if permission not in ALLOWED_PERMISSIONS:
            raise ValueError(f"Unsupported permission: {permission}")
        if permission not in manifest.permissions:
            raise ValueError(f"{extension_id} did not declare {permission}.")
        grants = self._read_approvals()
        current = set(grants.get(extension_id, []))
        if permission in current:
            return
        current.add(permission)
        grants[extension_id] = sorted(current)
        self._write_approvals(grants)
        self._append_audit("granted", extension_id, permission)

    def revoke(self, extension_id: str, permission: str) -> None:
        """Revoke a previously recorded permission grant."""
        self.get(extension_id)
        grants = self._read_approvals()
        current = set(grants.get(extension_id, []))
        if permission not in current:
            raise KeyError(f"No grant exists for {extension_id}: {permission}")
        current.remove(permission)
        if current:
            grants[extension_id] = sorted(current)
        else:
            grants.pop(extension_id, None)
        self._write_approvals(grants)
        self._append_audit("revoked", extension_id, permission)

    def remove(self, extension_id: str) -> None:
        """Remove a manifest and its grants while retaining the audit history."""
        target = self._extension_path(extension_id)
        if not target.is_file():
            raise KeyError(extension_id)
        grants = self._read_approvals()
        target.unlink()
        grants.pop(extension_id, None)
        self._write_approvals(grants)
        self._append_audit("removed", extension_id)
