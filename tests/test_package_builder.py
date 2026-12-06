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
