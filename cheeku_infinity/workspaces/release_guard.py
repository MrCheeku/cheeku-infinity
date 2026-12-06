"""App release preflight validator."""
import re
from pathlib import Path
from urllib.parse import urlsplit

SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")

def validate_release(manifest, repository_root):
    root = Path(repository_root).resolve(); checks = []
    def add(name, passed, detail): checks.append({"name": name, "passed": bool(passed), "detail": detail})
    add("app_name", isinstance(manifest.get("app_name"), str) and bool(manifest.get("app_name", "").strip()), "App name required.")
    version = manifest.get("version")
    add("version", isinstance(version, str) and bool(SEMVER.fullmatch(version)), "Use MAJOR.MINOR.PATCH.")
    platform = manifest.get("platform")
    add("platform", isinstance(platform, str) and platform in {"android","ios","web","desktop"}, "Unsupported platform.")
    for field in ("privacy_policy_url", "support_url"):
        value = manifest.get(field); parsed = urlsplit(value) if isinstance(value, str) else None
        add(field, bool(parsed and parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password), "Must be public HTTPS URL.")
    add("changelog", isinstance(manifest.get("changelog"), str) and bool(manifest.get("changelog", "").strip()), "Changelog required.")
    ok = False; artifact = manifest.get("artifact")
    if isinstance(artifact, str) and artifact.strip():
        candidate = (root / artifact).resolve()
        try: candidate.relative_to(root); ok = candidate.is_file() and candidate.stat().st_size > 0
        except (ValueError, OSError): pass
    add("artifact", ok, "Artifact must be non-empty and inside repository.")
    return {"ready": all(c["passed"] for c in checks), "passed": sum(c["passed"] for c in checks),
            "total": len(checks), "checks": checks}
