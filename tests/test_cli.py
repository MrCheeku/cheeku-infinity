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


    def test_direct_commands_cover_all_workspace_tools(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            scan_root = root / "source"
            scan_root.mkdir()
            (scan_root / "settings.env").write_text(
                "DB_PASSWORD=example_password_value",
                encoding="utf-8",
            )
            code, output, error = self.run_cli(
                ["sentinel", "scan", str(scan_root), "--json"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["finding_count"], 1)
            self.assertNotIn("example_password_value", output)

            plan_path = root / "plan.json"
            code, _, error = self.run_cli(
                [
                    "forgeflow",
                    "create",
                    str(plan_path),
                    "--project",
                    "CLI Demo",
                    "--task",
                    "Build",
                ]
            )
            self.assertEqual(code, 0, error)
            code, output, error = self.run_cli(["forgeflow", "progress", str(plan_path)])
            self.assertEqual(code, 0, error)
            self.assertIn("todo", output)

            command_spec = root / "command.json"
            command_spec.write_text(
                json.dumps({"arguments": [{"name": "--count", "type": "integer"}]}),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(
                ["commandfoundry", "parse", str(command_spec), "--count", "3"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["count"], 3)

            dataset = root / "dataset.jsonl"
            dataset.write_text('{"text":"sample"}\\n', encoding="utf-8")
            code, output, error = self.run_cli(["tinymind", "validate", str(dataset)])
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["valid_rows"], 1)

            html_file = root / "page.html"
            html_file.write_text(
                '<title>Demo</title><a href="/docs">Docs</a>',
                encoding="utf-8",
            )
            code, output, error = self.run_cli(
                ["websift", "extract", str(html_file), "--base-url", "https://example.com"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["title"], "Demo")

            code, output, error = self.run_cli(
                [
                    "edgepilot",
                    "generate",
                    "--server-name",
                    "example.com",
                    "--upstream",
                    "127.0.0.1:8080",
                ]
            )
            self.assertEqual(code, 0, error)
            self.assertIn("server_name example.com;", output)

            code, output, error = self.run_cli(
                ["tensorbridge", "benchmark", "--operation", "sha256", "--repetitions", "2"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["repetitions"], 2)

            graph_spec = root / "graph.json"
            graph_spec.write_text(
                json.dumps(
                    {
                        "direction": "LR",
                        "nodes": [
                            {"id": "Start", "label": "Start"},
                            {"id": "End", "label": "End"},
                        ],
                        "edges": [{"source": "Start", "target": "End", "label": "next"}],
                    }
                ),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(["graphcraft", "generate", str(graph_spec)])
            self.assertEqual(code, 0, error)
            self.assertIn("flowchart LR", output)

            ledger = root / "evidence.json"
            code, output, error = self.run_cli(
                [
                    "pulseresearch",
                    "--ledger",
                    str(ledger),
                    "add",
                    "--claim",
                    "A sourced claim",
                    "--source-url",
                    "https://example.com/source",
                ]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["id"], "E0001")

            code, output, error = self.run_cli(["interfacesmith", "audit", str(html_file)])
            self.assertEqual(code, 0, error)
            self.assertTrue(json.loads(output)["passed"])

            artifact = root / "app.aab"
            artifact.write_bytes(b"valid test artifact")
            release_manifest = root / "release.json"
            release_manifest.write_text(
                json.dumps(
                    {
                        "app_name": "Demo",
                        "version": "1.0.0",
                        "platform": "android",
                        "privacy_policy_url": "https://example.com/privacy",
                        "support_url": "https://example.com/support",
                        "changelog": "Initial release",
                        "artifact": "app.aab",
                    }
                ),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(
                ["releaseguard", "check", str(release_manifest), "--root", str(root)]
            )
            self.assertEqual(code, 0, error)
            self.assertTrue(json.loads(output)["ready"])

            incident_spec = root / "incident.json"
            incident_spec.write_text(
                json.dumps(
                    {
                        "id": "INC-1",
                        "title": "Test incident",
                        "severity": "SEV2",
                        "started_at": "2026-01-01T10:00:00Z",
                        "events": [
                            {
                                "timestamp": "2026-01-01T10:05:00Z",
                                "description": "Detected",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(
                ["opscompass", "report", str(incident_spec), "--json"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["events"][0]["description"], "Detected")

            vault_path = root / "vault"
            code, _, error = self.run_cli(
                [
                    "atlasdesk",
                    "--vault",
                    str(vault_path),
                    "create",
                    "first-note",
                    "First Note",
                    "--content",
                    "A note body",
                ]
            )
            self.assertEqual(code, 0, error)
            code, output, error = self.run_cli(
                ["atlasdesk", "--vault", str(vault_path), "search", "body"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output), ["first-note"])

            queue_path = root / "queue"
            code, output, error = self.run_cli(
                [
                    "fetchnest",
                    "--queue",
                    str(queue_path),
                    "enqueue",
                    "https://example.com/payload",
                    "payload.bin",
                ]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["status"], "queued")

            clip_spec = root / "clips.json"
            clip_spec.write_text(
                json.dumps(
                    {
                        "source": "demo.mp4",
                        "clips": [
                            {
                                "title": "Highlight",
                                "start_seconds": 1.0,
                                "end_seconds": 3.5,
                                "score": 0.9,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(["clipsmith", "export", str(clip_spec)])
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["clips"][0]["title"], "Highlight")



if __name__ == "__main__":
    unittest.main()
