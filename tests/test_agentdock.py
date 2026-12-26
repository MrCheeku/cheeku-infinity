import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from cheeku_infinity.agentdock import (
    ExtensionManifest,
    ManifestError,
    Registry,
    load_manifest,
    validate_manifest,
)
from cheeku_infinity.cli import main


def sample_manifest(**overrides):
    data = {
        "schema_version": 1,
        "id": "sample-agent",
        "name": "Sample Agent",
        "version": "1.2.3",
        "description": "A safe example extension manifest.",
        "author": "Mr.Cheeku",
        "permissions": ["workspace.read", "network.access"],
    }
    data.update(overrides)
    return data


class ManifestTests(unittest.TestCase):
    def test_valid_manifest_is_normalized(self):
        manifest = validate_manifest(sample_manifest(permissions=["network.access", "workspace.read"]))
        self.assertIsInstance(manifest, ExtensionManifest)
        self.assertEqual(manifest.permissions, ("network.access", "workspace.read"))
        self.assertEqual(manifest.to_dict()["id"], "sample-agent")

    def test_manifest_requires_json_object_and_all_fields(self):
        with self.assertRaisesRegex(ManifestError, "JSON object"):
            validate_manifest([])
        with self.assertRaisesRegex(ManifestError, "Missing required"):
            validate_manifest({"schema_version": 1})

    def test_manifest_rejects_unknown_fields_and_schema(self):
        with self.assertRaisesRegex(ManifestError, "Unknown fields"):
            validate_manifest(sample_manifest(extra="no"))
        with self.assertRaisesRegex(ManifestError, "Unsupported schema_version"):
            validate_manifest(sample_manifest(schema_version=2))

    def test_manifest_rejects_invalid_id_and_text_fields(self):
        for bad_id in ("../escape", "UPPERCASE", "has spaces", ""):
            with self.subTest(bad_id=bad_id), self.assertRaises(ManifestError):
                validate_manifest(sample_manifest(id=bad_id))
        with self.assertRaisesRegex(ManifestError, "name must"):
            validate_manifest(sample_manifest(name="  "))
        with self.assertRaisesRegex(ManifestError, "description must"):
            validate_manifest(sample_manifest(description=""))
        with self.assertRaisesRegex(ManifestError, "author must"):
            validate_manifest(sample_manifest(author=""))

    def test_manifest_rejects_invalid_versions_and_permissions(self):
        with self.assertRaisesRegex(ManifestError, "MAJOR.MINOR.PATCH"):
            validate_manifest(sample_manifest(version="v1"))
        with self.assertRaisesRegex(ManifestError, "JSON array"):
            validate_manifest(sample_manifest(permissions="workspace.read"))
        with self.assertRaisesRegex(ManifestError, "must be a string"):
            validate_manifest(sample_manifest(permissions=[3]))
        with self.assertRaisesRegex(ManifestError, "duplicates"):
            validate_manifest(sample_manifest(permissions=["workspace.read", "workspace.read"]))
        with self.assertRaisesRegex(ManifestError, "Unsupported permissions"):
            validate_manifest(sample_manifest(permissions=["root.access"]))

    def test_load_manifest_reports_invalid_json_and_missing_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            path.write_text("{broken", encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "Invalid JSON"):
                load_manifest(path)
            with self.assertRaisesRegex(ManifestError, "Cannot read manifest"):
                load_manifest(Path(folder) / "missing.json")

    def test_load_manifest_enforces_size_limit(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "large.json"
            path.write_text(" " * (256 * 1024 + 1), encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "size limit"):
                load_manifest(path)


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "permitdock"
        self.source = Path(self.temporary.name) / "source.json"
        self.source.write_text(json.dumps(sample_manifest()), encoding="utf-8")
        self.registry = Registry(self.root)

    def tearDown(self):
        self.temporary.cleanup()

    def test_add_list_and_inspect_manifest_without_execution(self):
        added = self.registry.add(self.source)
        self.assertEqual(added.id, "sample-agent")
        self.assertEqual(self.registry.list_extensions()[0]["name"], "Sample Agent")
        detail = self.registry.inspect("sample-agent")
        self.assertEqual(detail["granted_permissions"], [])
        self.assertTrue((self.root / "audit.jsonl").is_file())

    def test_duplicate_registration_is_rejected(self):
        self.registry.add(self.source)
        with self.assertRaises(FileExistsError):
            self.registry.add(self.source)

    def test_grant_requires_declared_permission_and_persists_consent(self):
        self.registry.add(self.source)
        with self.assertRaisesRegex(ValueError, "did not declare"):
            self.registry.grant("sample-agent", "workspace.write")
        with self.assertRaisesRegex(ValueError, "Unsupported permission"):
            self.registry.grant("sample-agent", "unknown.permission")
        self.registry.grant("sample-agent", "workspace.read")
        self.registry.grant("sample-agent", "workspace.read")
        refreshed = Registry(self.root)
        self.assertEqual(refreshed.inspect("sample-agent")["granted_permissions"], ["workspace.read"])

    def test_revoke_and_audit_history(self):
        self.registry.add(self.source)
        self.registry.grant("sample-agent", "workspace.read")
        self.registry.revoke("sample-agent", "workspace.read")
        with self.assertRaises(KeyError):
            self.registry.revoke("sample-agent", "workspace.read")
        rows = [json.loads(line) for line in (self.root / "audit.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([row["action"] for row in rows], ["registered", "granted", "revoked"])

    def test_remove_clears_manifest_and_grants_but_keeps_audit(self):
        self.registry.add(self.source)
        self.registry.grant("sample-agent", "workspace.read")
        self.registry.remove("sample-agent")
        self.assertEqual(self.registry.list_extensions(), [])
        self.assertEqual(
            [json.loads(line)["action"] for line in (self.root / "audit.jsonl").read_text(encoding="utf-8").splitlines()],
            ["registered", "granted", "removed"],
        )
        with self.assertRaises(KeyError):
            self.registry.remove("sample-agent")

    def test_registration_is_rejected_before_manifest_write_when_audit_is_full(self):
        with patch("cheeku_infinity.agentdock.MAX_AUDIT_BYTES", 0):
            with self.assertRaisesRegex(ManifestError, "not have enough capacity"):
                self.registry.add(self.source)

        manifest_file = self.registry.extensions_dir / "sample-agent.json"
        self.assertFalse(manifest_file.exists())
        self.assertFalse(self.registry.audit_file.exists())

    def test_grant_reserves_the_complete_audit_record_before_ledger_write(self):
        self.registry.add(self.source)
        current_size = self.registry.audit_file.stat().st_size
        # One byte of free capacity is not enough for a complete JSONL event.
        with patch("cheeku_infinity.agentdock.MAX_AUDIT_BYTES", current_size + 1):
            with self.assertRaisesRegex(ManifestError, "not have enough capacity"):
                self.registry.grant("sample-agent", "workspace.read")

        self.assertFalse(self.registry.approvals_file.exists())
        self.assertEqual(self.registry.inspect("sample-agent")["granted_permissions"], [])

    def test_revoke_is_rejected_before_ledger_write_when_audit_is_full(self):
        self.registry.add(self.source)
        self.registry.grant("sample-agent", "workspace.read")
        current_size = self.registry.audit_file.stat().st_size

        with patch("cheeku_infinity.agentdock.MAX_AUDIT_BYTES", current_size):
            with self.assertRaisesRegex(ManifestError, "not have enough capacity"):
                self.registry.revoke("sample-agent", "workspace.read")

        self.assertEqual(
            self.registry.inspect("sample-agent")["granted_permissions"],
            ["workspace.read"],
        )

    def test_remove_is_rejected_before_manifest_or_grant_changes_when_audit_is_full(self):
        self.registry.add(self.source)
        self.registry.grant("sample-agent", "workspace.read")
        current_size = self.registry.audit_file.stat().st_size

        with patch("cheeku_infinity.agentdock.MAX_AUDIT_BYTES", current_size):
            with self.assertRaisesRegex(ManifestError, "not have enough capacity"):
                self.registry.remove("sample-agent")

        self.assertEqual(self.registry.get("sample-agent").id, "sample-agent")
        self.assertEqual(
            self.registry.inspect("sample-agent")["granted_permissions"],
            ["workspace.read"],
        )

    def test_non_file_audit_path_blocks_registration(self):
        self.registry.root.mkdir(parents=True, exist_ok=True)
        self.registry.audit_file.mkdir()

        with self.assertRaisesRegex(ManifestError, "regular file"):
            self.registry.add(self.source)

        self.assertFalse((self.registry.extensions_dir / "sample-agent.json").exists())

    def test_symlink_audit_path_blocks_registration(self):
        self.registry.root.mkdir(parents=True, exist_ok=True)
        external_log = Path(self.temporary.name) / "external-audit.jsonl"
        external_log.write_text("", encoding="utf-8")
        try:
            self.registry.audit_file.symlink_to(external_log)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks are not available on this platform.")

        with self.assertRaisesRegex(ManifestError, "symbolic link"):
            self.registry.add(self.source)
        self.assertFalse((self.registry.extensions_dir / "sample-agent.json").exists())
        self.assertEqual(external_log.read_text(encoding="utf-8"), "")

    def test_oversized_audit_log_blocks_grant_before_state_change(self):
        self.registry.add(self.source)
        current_size = self.registry.audit_file.stat().st_size

        with patch("cheeku_infinity.agentdock.MAX_AUDIT_BYTES", current_size - 1):
            with self.assertRaisesRegex(ManifestError, "reached its configured size limit"):
                self.registry.grant("sample-agent", "workspace.read")

        self.assertFalse(self.registry.approvals_file.exists())
        self.assertEqual(self.registry.inspect("sample-agent")["granted_permissions"], [])

    def test_concurrent_permission_grants_do_not_overwrite_each_other(self):
        self.source.write_text(
            json.dumps(
                sample_manifest(
                    permissions=["workspace.read", "workspace.write"]
                )
            ),
            encoding="utf-8",
        )
        self.registry.add(self.source)
        script = "\n".join(
            [
                "import sys",
                "from cheeku_infinity.agentdock import Registry",
                "Registry(sys.argv[1]).grant('sample-agent', sys.argv[2])",
            ]
        )
        permissions = ["workspace.read", "workspace.write"]

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [
                executor.submit(
                    subprocess.run,
                    [sys.executable, "-c", script, str(self.root), permission],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                for permission in permissions
            ]
            results = [future.result(timeout=20) for future in futures]

        self.assertTrue(
            all(result.returncode == 0 for result in results),
            [result.stderr for result in results],
        )
        self.assertEqual(
            self.registry.inspect("sample-agent")["granted_permissions"],
            permissions,
        )
        audit_rows = [
            json.loads(line)
            for line in self.registry.audit_file.read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual([row["action"] for row in audit_rows], [
            "registered",
            "granted",
            "granted",
        ])

    def test_unknown_extension_and_invalid_id_are_rejected(self):
        with self.assertRaises(KeyError):
            self.registry.get("not-installed")
        with self.assertRaises(ValueError):
            self.registry.get("../outside")

    def test_corrupt_permission_ledger_is_not_silently_overwritten(self):
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "approvals.json").write_text("not-json", encoding="utf-8")
        with self.assertRaisesRegex(ManifestError, "Cannot read permission ledger"):
            self.registry.list_extensions()

    def test_ledger_schema_and_entries_are_validated(self):
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "approvals.json").write_text(
            json.dumps({"schema_version": 2, "grants": {}}), encoding="utf-8"
        )
        with self.assertRaisesRegex(ManifestError, "unsupported"):
            self.registry.list_extensions()
        (self.root / "approvals.json").write_text(
            json.dumps({"schema_version": 1, "grants": {"bad/id": []}}), encoding="utf-8"
        )
        with self.assertRaisesRegex(ManifestError, "invalid extension ID"):
            self.registry.list_extensions()
        (self.root / "approvals.json").write_text(
            json.dumps({"schema_version": 1, "grants": {"sample-agent": "bad"}}), encoding="utf-8"
        )
        with self.assertRaisesRegex(ManifestError, "entry"):
            self.registry.list_extensions()

    def test_registry_uses_environment_override(self):
        import os
        from unittest.mock import patch
        with patch.dict(os.environ, {"CHEEKU_INFINITY_PERMITDOCK_HOME": str(self.root)}):
            self.assertEqual(Registry().root, self.root)


class PermitDockCliTests(unittest.TestCase):
    def test_cli_validate_add_list_grant_revoke_remove(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            source = base / "manifest.json"
            source.write_text(json.dumps(sample_manifest()), encoding="utf-8")
            store = str(base / "store")
            self.assertEqual(main(["permitdock", "--store", store, "validate", str(source)]), 0)
            self.assertEqual(main(["permitdock", "--store", store, "add", str(source)]), 0)
            self.assertEqual(main(["permitdock", "--store", store, "list", "--json"]), 0)
            self.assertEqual(main(["permitdock", "--store", store, "inspect", "sample-agent"]), 0)
            self.assertEqual(main(["permitdock", "--store", store, "grant", "sample-agent", "workspace.read"]), 0)
            self.assertEqual(main(["permitdock", "--store", store, "revoke", "sample-agent", "workspace.read"]), 0)
            self.assertEqual(main(["permitdock", "--store", store, "remove", "sample-agent"]), 0)

    def test_cli_rejects_invalid_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "bad.json"
            bad.write_text("{}", encoding="utf-8")
            code = main(["permitdock", "validate", str(bad)])
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()

    def test_load_manifest_rejects_symbolic_link_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "real-manifest.json"
            link = root / "linked-manifest.json"
            target.write_text(json.dumps(sample_manifest()), encoding="utf-8")
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("Symlinks are not available on this platform.")

            with self.assertRaisesRegex(ManifestError, "symbolic links are not allowed"):
                load_manifest(link)

