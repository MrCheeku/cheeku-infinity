#!/usr/bin/env python3
"""Build one independent wheel and source distribution for a CHEEKU INFINITY workspace."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
_IMPORT_NAME = re.compile(r"^[a-z][a-z0-9_]{1,63}$")


def load_registry(root: Path = ROOT) -> dict[str, dict[str, str]]:
    try:
        data = json.loads((root / "packages" / "workspaces.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read workspace package registry: {exc}") from exc
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Unsupported workspace package registry schema.")
    rows = data.get("workspaces")
    if not isinstance(rows, list) or len(rows) != 16:
        raise ValueError("Package registry must contain exactly 16 workspace definitions.")
    required = {"id", "module", "import_name", "distribution_name", "description", "source", "test", "readme"}
    result: dict[str, dict[str, str]] = {}
    dist_names: set[str] = set()
    import_names: set[str] = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != required:
            raise ValueError("Every package definition must contain the exact required fields.")
        if not all(isinstance(row[key], str) and row[key].strip() for key in required):
            raise ValueError("Package registry fields must be non-empty strings.")
        if row["id"] in result:
            raise ValueError(f"Duplicate workspace ID: {row['id']}")
        if not _IMPORT_NAME.fullmatch(row["import_name"]):
            raise ValueError(f"Invalid import package name: {row['import_name']}")
        if row["distribution_name"] in dist_names or row["import_name"] in import_names:
            raise ValueError("Distribution names and import names must be unique.")
        for field in ("source", "test", "readme"):
            relative = Path(row[field])
            if relative.is_absolute() or ".." in relative.parts or not (root / relative).is_file():
                raise ValueError(f"Invalid or missing {field} path for {row['id']}.")
        result[row["id"]] = row
        dist_names.add(row["distribution_name"])
        import_names.add(row["import_name"])
    return result


def validate_version(version: str) -> str:
    if not isinstance(version, str) or not _VERSION.fullmatch(version):
        raise ValueError("Version must use numeric MAJOR.MINOR.PATCH format.")
    return version


def validate_release_inputs(workspace: str, version: str, root: Path = ROOT) -> tuple[str, dict[str, str]]:
    """Validate a workspace/version pair using the canonical package registry."""
    validated_version = validate_version(version)
    if not isinstance(workspace, str):
        raise ValueError("Workspace ID must be a string.")
    registry = load_registry(root)
    entry = registry.get(workspace)
    if entry is None:
        raise ValueError(f"Unknown workspace ID: {workspace}")
    return validated_version, entry


def _toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=True)


def build_workspace(workspace: str, version: str, output_dir: Path, *,
                    run_tests: bool = False, root: Path = ROOT) -> list[Path]:
    version, entry = validate_release_inputs(workspace, version, root)

    if run_tests:
        subprocess.run([sys.executable, "-m", "pytest", "-q", entry["test"]], cwd=root, check=True)

    output_dir = output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    package_name = entry["distribution_name"]
    import_name = entry["import_name"]
    with tempfile.TemporaryDirectory(prefix=f"cheeku-{workspace}-") as temporary:
        stage = Path(temporary) / "package"
        package_dir = stage / "src" / import_name
        package_dir.mkdir(parents=True)
        shutil.copy2(root / entry["source"], package_dir / "__init__.py")
        shutil.copy2(root / "LICENSE", stage / "LICENSE")

        readme = f"""# {package_name}

Independent Python distribution for the {workspace} workspace in CHEEKU INFINITY.

- Version: {version}
- Import package: {import_name}
- Requirements: Python 3.10 or later; standard library runtime
- Source repository: https://github.com/MrCheeku/cheeku-infinity
- Workspace documentation: https://github.com/MrCheeku/cheeku-infinity/blob/main/{entry["readme"]}

{entry["description"]}

This distribution is built from the canonical workspace source file. See the workspace guide for supported API details and limitations.
"""
        (stage / "README.md").write_text(readme, encoding="utf-8")
        pyproject = f"""[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = {_toml_string(package_name)}
version = {_toml_string(version)}
description = {_toml_string(entry["description"])}
readme = "README.md"
requires-python = ">=3.10"
license = {{ file = "LICENSE" }}
authors = [{{ name = "Mr.Cheeku" }}]
classifiers = [
  "Development Status :: 3 - Alpha",
  "License :: OSI Approved :: MIT License",
  "Operating System :: OS Independent",
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.10",
  "Programming Language :: Python :: 3.11",
  "Programming Language :: Python :: 3.12",
  "Programming Language :: Python :: 3.13"
]

[project.urls]
Homepage = "https://github.com/MrCheeku/cheeku-infinity"
Repository = "https://github.com/MrCheeku/cheeku-infinity"
Documentation = "https://github.com/MrCheeku/cheeku-infinity/blob/main/{entry["readme"]}"

[tool.setuptools]
package-dir = {{"" = "src"}}
packages = [{_toml_string(import_name)}]
"""
        (stage / "pyproject.toml").write_text(pyproject, encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "build", "--sdist", "--wheel", "--outdir", str(output_dir), str(stage)],
            cwd=root,
            check=True,
        )

    artifacts = sorted(output_dir.glob(f"{package_name.replace('-', '_')}-{version}*"))
    if len(artifacts) != 2 or not any(item.suffix == ".whl" for item in artifacts) or not any(item.name.endswith(".tar.gz") for item in artifacts):
        raise RuntimeError(f"Expected one wheel and one source archive for {package_name}.")
    return artifacts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace")
    parser.add_argument("--version")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist" / "workspaces")
    parser.add_argument("--run-tests", action="store_true")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--validate-only", action="store_true", help="Validate release inputs without building artifacts")
    args = parser.parse_args(argv)
    if args.list and args.validate_only:
        parser.error("--list and --validate-only cannot be used together")
    if args.list:
        for workspace, entry in sorted(load_registry().items()):
            print(f"{workspace}\t{entry['distribution_name']}\t{entry['import_name']}")
        return 0
    if not args.workspace or not args.version:
        parser.error("--workspace and --version are required unless --list is used")
    if args.validate_only:
        try:
            version, entry = validate_release_inputs(args.workspace, args.version)
        except (OSError, ValueError) as exc:
            print(f"Release input validation failed: {exc}", file=sys.stderr)
            return 2
        print(f"Validated release inputs: {entry['id']} v{version}")
        return 0
    try:
        artifacts = build_workspace(args.workspace, args.version, args.output_dir, run_tests=args.run_tests)
        for artifact in artifacts:
            print(artifact)
    except (OSError, ValueError, subprocess.CalledProcessError, RuntimeError) as exc:
        print(f"Package build failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
