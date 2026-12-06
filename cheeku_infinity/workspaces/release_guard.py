"""Strict app release preflight validator; never publishes or signs artifacts."""
import re
from pathlib import Path
from urllib.parse import urlsplit

SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
PLATFORMS = frozenset({"android", "ios", "web", "desktop"})


def validate_release(manifest, repository_root):
    if not isinstance(manifest, dict):
        raise TypeError("manifest must be a mapping.")
    root = Path(repository_root).expanduser().resolve()
    checks = []

    def add(name, passed, detail):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    app_name = manifest.get("app_name")
    add("app_name", isinstance(app_name, str) and bool(app_name.strip()) and len(app_name) <= 120,
        "App name must be a non-empty string of at most 120 characters.")
    version = manifest.get("version")
    add("version", isinstance(version, str) and bool(SEMVER.fullmatch(version)),
        "Version must use MAJOR.MINOR.PATCH.")
    platform = manifest.get("platform")
    add("platform", isinstance(platform, str) and platform in PLATFORMS,
        "Platform must be android, ios, web, or desktop.")
    for field in ("privacy_policy_url", "support_url"):
        value = manifest.get(field)
        parsed = None
        if isinstance(value, str) and len(value) <= 4096:
            try:
                parsed = urlsplit(value)
                _ = parsed.port
            except ValueError:
                parsed = None
        valid = bool(
            parsed and parsed.scheme == "https" and parsed.hostname
            and not parsed.username and not parsed.password
        )
        add(field, valid, f"{field} must be a bounded public HTTPS URL.")
    changelog = manifest.get("changelog")
    add("changelog", isinstance(changelog, str) and bool(changelog.strip()) and len(changelog) <= 10_000,
        "A changelog entry of at most 10,000 characters is required.")

    artifact_ok = False
    artifact = manifest.get("artifact")
    if isinstance(artifact, str) and artifact.strip() and len(artifact) <= 1024:
        relative = Path(artifact)
        if not relative.is_absolute() and ".." not in relative.parts:
            candidate = root / relative
            try:
                resolved = candidate.resolve(strict=True)
                resolved.relative_to(root)
                artifact_ok = candidate.is_file() and not candidate.is_symlink() and resolved.stat().st_size > 0
            except (ValueError, OSError):
                artifact_ok = False
    add("artifact", artifact_ok, "Artifact must be a non-empty regular file inside the repository root.")
    return {
        "ready": all(item["passed"] for item in checks),
        "passed": sum(item["passed"] for item in checks),
        "total": len(checks),
        "checks": checks,
    }
