import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_workspace_package", ROOT / "scripts" / "build_workspace_package.py")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def test_registry_has_sixteen_unique_installable_packages():
    registry = MODULE.load_registry()
    assert len(registry) == 16
    assert len({row["distribution_name"] for row in registry.values()}) == 16
    assert len({row["import_name"] for row in registry.values()}) == 16
    assert "agentdock" in registry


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
    validated_version, entry = MODULE.validate_release_inputs("agentdock", version)
    assert validated_version == version
    assert entry["id"] == "agentdock"


@pytest.mark.parametrize(
    "version",
    [
        "v1.0.0",
        "1.0",
        "01.0.0",
        "1.0.0-beta",
        "",
        "1.0.0\\n",
        "1.0.0; echo unsafe",
        "$(touch /tmp/cheeku-release-input-injection)",
        "1.0.0/../../artifact",
    ],
)
def test_release_input_validation_rejects_invalid_or_shell_like_versions(version):
    with pytest.raises(ValueError, match="Version must use numeric MAJOR.MINOR.PATCH format"):
        MODULE.validate_release_inputs("agentdock", version)


def test_release_input_validation_rejects_unknown_workspace():
    with pytest.raises(ValueError, match="Unknown workspace ID"):
        MODULE.validate_release_inputs("not-a-workspace", "1.0.0")


def test_release_input_validation_rejects_non_string_workspace():
    with pytest.raises(ValueError, match="Workspace ID must be a string"):
        MODULE.validate_release_inputs(None, "1.0.0")


def test_validate_only_cli_reports_validated_release_inputs(capsys):
    assert MODULE.main([
        "--workspace", "agentdock", "--version", "1.2.3", "--validate-only"
    ]) == 0
    assert "Validated release inputs: agentdock v1.2.3" in capsys.readouterr().out


def test_validate_only_cli_rejects_unsafe_version_without_building(capsys):
    assert MODULE.main([
        "--workspace", "agentdock", "--version", "$(touch /tmp/nope)", "--validate-only"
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
