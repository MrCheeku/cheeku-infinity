import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cheeku_infinity.catalog import PROJECTS, workspace_path
from cheeku_infinity.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(args)
        return code, out.getvalue(), err.getvalue()

    def test_list_json_has_sixteen_workspaces(self):
        code, output, _ = self.run_cli(["list", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(output)), 16)

    def test_filter_by_kind_and_domain(self):
        code, output, _ = self.run_cli(["list", "--kind", "application"])
        self.assertEqual(code, 0)
        self.assertIn("atlasdesk", output)
        self.assertNotIn("websift", output)
        code, output, _ = self.run_cli(["list", "--domain", "research"])
        self.assertEqual(code, 0)
        self.assertIn("pulseresearch", output)

    def test_info_and_unknown_workspace(self):
        code, output, _ = self.run_cli(["info", "forgeflow"])
        self.assertEqual(code, 0)
        self.assertIn("ForgeFlow", output)
        self.assertNotIn("github.com", output)
        code, _, error = self.run_cli(["info", "missing"])
        self.assertEqual(code, 2)
        self.assertIn("Unknown workspace", error)

    def test_open_prints_internal_documentation(self):
        code, output, _ = self.run_cli(["open", "forgeflow"])
        self.assertEqual(code, 0)
        self.assertIn("ForgeFlow", output)

    def test_open_unknown_and_missing_readme(self):
        code, _, error = self.run_cli(["open", "missing"])
        self.assertEqual(code, 2)
        self.assertIn("Unknown workspace", error)
        with tempfile.TemporaryDirectory() as folder:
            fake = {"id":"temporary","path":folder,"kind":"tool","domain":"test",
                    "name":"Temporary","description":"test","status":"workspace"}
            with (
                patch("cheeku_infinity.cli.PROJECT_BY_ID", {"temporary":fake}),
                patch("cheeku_infinity.cli.workspace_path", return_value=Path(folder)),
            ):
                code, _, error = self.run_cli(["open", "temporary"])
            self.assertEqual(code, 1)
            self.assertIn("documentation missing", error)

    def test_open_rejects_symlinked_documentation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "workspace"
            root.mkdir()
            external = Path(folder) / "outside.md"
            external.write_text("# Outside\n", encoding="utf-8")
            try:
                (root / "README.md").symlink_to(external)
            except (OSError, NotImplementedError):
                self.skipTest("Symlinks are not available on this platform.")

            fake = {
                "id": "temporary",
                "path": str(root),
                "kind": "tool",
                "domain": "test",
                "name": "Temporary",
                "description": "test",
                "status": "workspace",
            }
            with (
                patch("cheeku_infinity.cli.PROJECT_BY_ID", {"temporary": fake}),
                patch("cheeku_infinity.cli.workspace_path", return_value=root),
            ):
                code, output, error = self.run_cli(["open", "temporary"])

            self.assertEqual(code, 1)
            self.assertEqual(output, "")
            self.assertIn("cannot be a symbolic link", error)
            self.assertEqual(external.read_text(encoding="utf-8"), "# Outside\n")

    def test_open_reports_unreadable_documentation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            readme = root / "README.md"
            readme.write_text("temporary", encoding="utf-8")
            fake = {
                "id": "temporary",
                "path": folder,
                "kind": "tool",
                "domain": "test",
                "name": "Temporary",
                "description": "test",
                "status": "workspace",
            }
            with (
                patch("cheeku_infinity.cli.PROJECT_BY_ID", {"temporary": fake}),
                patch("cheeku_infinity.cli.workspace_path", return_value=root),
                patch.object(Path, "read_text", side_effect=PermissionError("access denied")),
            ):
                code, output, error = self.run_cli(["open", "temporary"])

            self.assertEqual(code, 1)
            self.assertEqual(output, "")
            self.assertIn("Unable to read workspace documentation", error)
            self.assertIn("access denied", error)

    def test_doctor_checks_all_workspaces(self):
        code, output, _ = self.run_cli(["doctor"])
        self.assertEqual(code, 0)
        self.assertIn("16 first-party workspace folders", output)

    def test_doctor_reports_invalid_and_missing_workspaces(self):
        original = workspace_path
        def resolve(project_id):
            if project_id == PROJECTS[0]["id"]:
                raise KeyError(project_id)
            if project_id == PROJECTS[1]["id"]:
                return Path("/definitely/missing/workspace")
            return original(project_id)
        with patch("cheeku_infinity.cli.workspace_path", side_effect=resolve):
            code, _, error = self.run_cli(["doctor"])
        self.assertEqual(code, 1)
        self.assertIn(PROJECTS[0]["id"], error)
        self.assertIn(PROJECTS[1]["id"], error)


if __name__ == "__main__":
    unittest.main()
