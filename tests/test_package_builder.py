import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_workspace_package", ROOT / "scripts" / "build_workspace_package.py")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def _isolated_registry(root: Path) -> tuple[Path, dict]:
    """Copy only the files referenced by the canonical package registry."""
    repository = root / "repo"
    registry_source = ROOT / "packages" / "workspaces.json"
    registry_data = json.loads(registry_source.read_text(encoding="utf-8"))
    registry_target = repository / "packages" / "workspaces.json"
    registry_target.parent.mkdir(parents=True)
    shutil.copy2(registry_source, registry_target)
    shutil.copy2(ROOT / "LICENSE", repository / "LICENSE")

    copied = set()
    for entry in registry_data["workspaces"]:
        for field in ("source", "test", "readme"):
            relative = entry[field]
            if relative in copied:
                continue
            source = ROOT / relative
            target = repository / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            copied.add(relative)
    return repository, registry_data


@pytest.mark.parametrize("field", ["source", "test", "readme"])
def test_registry_rejects_symlinked_workspace_files(tmp_path, field):
    repository, registry_data = _isolated_registry(tmp_path)
    entry = registry_data["workspaces"][0]
    relative = entry[field]
    target = repository / relative
    outside = tmp_path / "external-file"
    outside.write_text("external content", encoding="utf-8")
    target.unlink()
    try:
        target.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")

    with pytest.raises(ValueError, match="symbolic links"):
        MODULE.load_registry(repository)


def test_registry_rejects_symlinked_parent_directory(tmp_path):
    repository, _ = _isolated_registry(tmp_path)
    workspace_dir = repository / "cheeku_infinity" / "workspaces"
    shutil.rmtree(workspace_dir)
    outside_dir = tmp_path / "external-workspaces"
    outside_dir.mkdir()
    (outside_dir / "sentinel_audit.py").write_text("external source", encoding="utf-8")
    try:
        workspace_dir.symlink_to(outside_dir, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory symlinks are not available on this platform.")

    with pytest.raises(ValueError, match="symbolic links"):
        MODULE.load_registry(repository)


def test_builder_rejects_symlinked_license_before_creating_artifacts(tmp_path):
    repository, registry_data = _isolated_registry(tmp_path)
    license_path = repository / "LICENSE"
    external_license = tmp_path / "external-license"
    external_license.write_text("External license content", encoding="utf-8")
    license_path.unlink()
    try:
        license_path.symlink_to(external_license)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")

    output = tmp_path / "artifacts"
    with pytest.raises(ValueError, match="symbolic links"):
        MODULE.build_workspace(
            registry_data["workspaces"][0]["id"],
            "1.0.0",
            output,
            root=repository,
        )
    assert not output.exists()


@pytest.mark.parametrize(
    "bad_path",
    [
        "../outside.py",
        "/etc/passwd",
        r"..\outside.py",
        r"C:\outside.py",
        "./cheeku_infinity/workspaces/sentinel_audit.py",
        "cheeku_infinity//workspaces/sentinel_audit.py",
    ],
)
def test_registry_rejects_noncanonical_or_escaping_paths(tmp_path, bad_path):
    repository, registry_data = _isolated_registry(tmp_path)
    registry_data["workspaces"][0]["source"] = bad_path
    registry_path = repository / "packages" / "workspaces.json"
    registry_path.write_text(json.dumps(registry_data), encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid"):
        MODULE.load_registry(repository)


def test_registry_file_itself_cannot_be_a_symlink(tmp_path):
    repository, _ = _isolated_registry(tmp_path)
    registry_path = repository / "packages" / "workspaces.json"
    external_registry = tmp_path / "external-registry.json"
    shutil.copy2(registry_path, external_registry)
    registry_path.unlink()
    try:
        registry_path.symlink_to(external_registry)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")

    with pytest.raises(ValueError, match="symbolic links"):
        MODULE.load_registry(repository)


@pytest.mark.parametrize("field", ["source", "test"])
def test_builder_revalidates_paths_before_test_execution_or_source_copy(
    tmp_path, monkeypatch, field
):
    repository, registry_data = _isolated_registry(tmp_path)
    entry = registry_data["workspaces"][0]
    relative = entry[field]
    target = repository / relative
    outside = tmp_path / "external-file"
    outside.write_text("external content", encoding="utf-8")
    target.unlink()
    try:
        target.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")

    # Simulate a path being replaced after the initial registry validation.
    monkeypatch.setattr(MODULE, "load_registry", lambda _root: {entry["id"]: entry})
    invoked = []
    monkeypatch.setattr(MODULE.subprocess, "run", lambda *args, **kwargs: invoked.append(args))
    output = tmp_path / "artifacts"

    with pytest.raises(ValueError, match="symbolic links"):
        MODULE.build_workspace(
            entry["id"],
            "1.0.0",
            output,
            run_tests=(field == "test"),
            root=repository,
        )

    assert not invoked
    assert not output.exists()


def test_registry_has_sixteen_unique_installable_packages():
    registry = MODULE.load_registry()
    assert len(registry) == 16
    assert len({row["distribution_name"] for row in registry.values()}) == 16
    assert len({row["import_name"] for row in registry.values()}) == 16
    assert "permitdock" in registry


@pytest.mark.parametrize("version", ["0.1.0", "1.2.3", "10.20.30"])
def test_semver_accepts_numeric_release_versions(version):
    assert MODULE.validate_version(version) == version


@pytest.mark.parametrize("version", ["v1.0.0", "1.0", "01.0.0", "1.0.0-beta", "", "1.0.0\n"])
def test_semver_rejects_invalid_release_versions(version):
    with pytest.raises(ValueError):
        MODULE.validate_version(version)


def test_package_registry_paths_are_real_and_relative():
    for entry in MODULE.load_registry().values():
        for key in ("source", "test", "readme"):
            path = Path(entry[key])
            assert not path.is_absolute() and ".." not in path.parts
            assert (ROOT / path).is_file()


@pytest.mark.parametrize("version", ["0.1.0", "1.2.3", "10.20.30"])
def test_release_input_validation_accepts_registered_workspace_and_version(version):
    validated_version, entry = MODULE.validate_release_inputs("permitdock", version)
    assert validated_version == version
    assert entry["id"] == "permitdock"


@pytest.mark.parametrize(
    "version",
    [
        "v1.0.0",
        "1.0",
        "01.0.0",
        "1.0.0-beta",
        "",
        "1.0.0\n",
        "1.0.0; echo unsafe",
        "$(touch /tmp/cheeku-release-input-injection)",
        "1.0.0/../../artifact",
    ],
)
def test_release_input_validation_rejects_invalid_or_shell_like_versions(version):
    with pytest.raises(ValueError, match="Version must use numeric MAJOR.MINOR.PATCH format"):
        MODULE.validate_release_inputs("permitdock", version)


def test_release_input_validation_rejects_unknown_workspace():
    with pytest.raises(ValueError, match="Unknown workspace ID"):
        MODULE.validate_release_inputs("not-a-workspace", "1.0.0")


def test_release_input_validation_rejects_non_string_workspace():
    with pytest.raises(ValueError, match="Workspace ID must be a string"):
        MODULE.validate_release_inputs(None, "1.0.0")


def test_validate_only_cli_reports_validated_release_inputs(capsys):
    assert MODULE.main([
        "--workspace", "permitdock", "--version", "1.2.3", "--validate-only"
    ]) == 0
    assert "Validated release inputs: permitdock v1.2.3" in capsys.readouterr().out


def test_validate_only_cli_rejects_unsafe_version_without_building(capsys):
    assert MODULE.main([
        "--workspace", "permitdock", "--version", "$(touch /tmp/nope)", "--validate-only"
    ]) == 2
    assert "Release input validation failed" in capsys.readouterr().err


def test_validate_only_cli_rejects_unknown_workspace(capsys):
    assert MODULE.main([
        "--workspace", "unknown", "--version", "1.2.3", "--validate-only"
    ]) == 2
    assert "Unknown workspace ID" in capsys.readouterr().err


def test_validate_only_cannot_be_combined_with_list():
    with pytest.raises(SystemExit) as error:
        MODULE.main(["--list", "--validate-only"])
    assert error.value.code == 2
