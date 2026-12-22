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
        self.assertIn("noteharbor", output)
        self.assertNotIn("pagelens", output)
        code, output, _ = self.run_cli(["list", "--domain", "research"])
        self.assertEqual(code, 0)
        self.assertIn("citeledger", output)

    def test_info_and_unknown_workspace(self):
        code, output, _ = self.run_cli(["info", "plansmith"])
        self.assertEqual(code, 0)
        self.assertIn("PlanSmith", output)
        self.assertNotIn("github.com", output)
        code, _, error = self.run_cli(["info", "missing"])
        self.assertEqual(code, 2)
        self.assertIn("Unknown workspace", error)

    def test_open_prints_internal_documentation(self):
        code, output, _ = self.run_cli(["open", "plansmith"])
        self.assertEqual(code, 0)
        self.assertIn("PlanSmith", output)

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

    def test_interactive_browse_handles_invalid_choice_and_opens_readme(self):
        answers = iter(["0", "2", "o", "q"])
        output = io.StringIO()
        with (
            patch("builtins.input", side_effect=lambda _prompt: next(answers)),
            contextlib.redirect_stdout(output),
        ):
            code = main(["browse"])

        self.assertEqual(code, 0)
        self.assertIn("Enter a number from 1 to 16", output.getvalue())
        self.assertIn("PlanSmith", output.getvalue())
        self.assertIn("Engineering task plans", output.getvalue())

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
                ["keysweep", "scan", str(scan_root), "--json"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["finding_count"], 1)
            self.assertNotIn("example_password_value", output)

            plan_path = root / "plan.json"
            code, _, error = self.run_cli(
                [
                    "plansmith",
                    "create",
                    str(plan_path),
                    "--project",
                    "CLI Demo",
                    "--task",
                    "Build",
                ]
            )
            self.assertEqual(code, 0, error)
            code, output, error = self.run_cli(["plansmith", "progress", str(plan_path)])
            self.assertEqual(code, 0, error)
            self.assertIn("todo", output)

            command_spec = root / "command.json"
            command_spec.write_text(
                json.dumps({"arguments": [{"name": "--count", "type": "integer"}]}),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(
                ["argcraft", "parse", str(command_spec), "--count", "3"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["count"], 3)

            dataset = root / "dataset.jsonl"
            dataset.write_text('{"text":"sample"}\n', encoding="utf-8")
            code, output, error = self.run_cli(["rowcheck", "validate", str(dataset)])
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["valid_rows"], 1)

            html_file = root / "page.html"
            html_file.write_text(
                '<title>Demo</title><a href="/docs">Docs</a>',
                encoding="utf-8",
            )
            code, output, error = self.run_cli(
                ["pagelens", "extract", str(html_file), "--base-url", "https://example.com"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["title"], "Demo")

            code, output, error = self.run_cli(
                [
                    "proxypilot",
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
                ["timebench", "benchmark", "--operation", "sha256", "--repetitions", "2"]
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
            code, output, error = self.run_cli(["nodeweave", "generate", str(graph_spec)])
            self.assertEqual(code, 0, error)
            self.assertIn("flowchart LR", output)

            ledger = root / "evidence.json"
            code, output, error = self.run_cli(
                [
                    "citeledger",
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

            code, output, error = self.run_cli(["accesslens", "audit", str(html_file)])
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
                ["preshipcheck", "check", str(release_manifest), "--root", str(root)]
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
                ["incidentflow", "report", str(incident_spec), "--json"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["events"][0]["description"], "Detected")

            vault_path = root / "vault"
            code, _, error = self.run_cli(
                [
                    "noteharbor",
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
                ["noteharbor", "--vault", str(vault_path), "search", "body"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output), ["first-note"])

            queue_path = root / "queue"
            code, output, error = self.run_cli(
                [
                    "hashfetch",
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
            code, output, error = self.run_cli(["cuesmith", "export", str(clip_spec)])
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["clips"][0]["title"], "Highlight")



    def test_renamed_cli_commands_cover_secondary_operations(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            # KeySweep text output redacts the secret in its terminal summary.
            scan_root = root / "scan"
            scan_root.mkdir()
            (scan_root / "settings.env").write_text(
                "DB_PASSWORD=another_password_secret_value",
                encoding="utf-8",
            )
            code, output, error = self.run_cli(["keysweep", "scan", str(scan_root)])
            self.assertEqual(code, 0, error)
            self.assertIn("[REDACTED]", output)
            self.assertNotIn("another_password_secret_value", output)

            # PlanSmith validates, transitions, and appends tasks to a saved plan.
            plan = root / "tasks.json"
            code, _, error = self.run_cli(
                ["plansmith", "create", str(plan), "--project", "Secondary checks", "--task", "Build"]
            )
            self.assertEqual(code, 0, error)
            code, output, error = self.run_cli(["plansmith", "validate", str(plan)])
            self.assertEqual(code, 0, error)
            self.assertIn('"valid": true', output)
            code, _, error = self.run_cli(["plansmith", "transition", str(plan), "T001", "done"])
            self.assertEqual(code, 0, error)
            code, _, error = self.run_cli(["plansmith", "add-task", str(plan), "T002", "Review"])
            self.assertEqual(code, 0, error)

            # ArgCraft validates a declarative schema and renders parser help.
            spec = root / "args.json"
            spec.write_text(
                json.dumps({"arguments": [{"name": "--output", "type": "string"}]}),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(["argcraft", "validate", str(spec)])
            self.assertEqual(code, 0, error)
            self.assertIn('"valid": true', output)
            code, output, error = self.run_cli(["argcraft", "generate", str(spec)])
            self.assertEqual(code, 0, error)
            self.assertIn("--output", output)

            # RowCheck reports invalid records with a non-zero status.
            bad_dataset = root / "bad.jsonl"
            bad_dataset.write_text('{"text":""}\n', encoding="utf-8")
            code, output, error = self.run_cli(["rowcheck", "validate", str(bad_dataset)])
            self.assertEqual(code, 1, error)
            self.assertEqual(json.loads(output)["invalid_rows"], 1)

            # ProxyPilot writes a validated NGINX config to the requested file.
            proxy_output = root / "nginx.conf"
            code, output, error = self.run_cli(
                [
                    "proxypilot",
                    "generate",
                    "--server-name",
                    "example.org",
                    "--upstream",
                    "127.0.0.1:9000",
                    "--output",
                    str(proxy_output),
                ]
            )
            self.assertEqual(code, 0, error)
            self.assertTrue(proxy_output.is_file())
            self.assertIn("server_name example.org;", proxy_output.read_text(encoding="utf-8"))

            # TimeBench ranks a saved collection of benchmark samples.
            benchmarks = root / "benchmarks.json"
            benchmarks.write_text(
                json.dumps({"slow": {"median_ms": 3.0}, "fast": {"median_ms": 0.5}}),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(["timebench", "rank", str(benchmarks)])
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)[0]["name"], "fast")

            # NodeWeave writes a generated diagram to a file.
            graph = root / "graph.json"
            graph.write_text(
                json.dumps(
                    {
                        "nodes": [{"id": "A", "label": "Start"}, {"id": "B", "label": "Finish"}],
                        "edges": [{"source": "A", "target": "B"}],
                    }
                ),
                encoding="utf-8",
            )
            graph_output = root / "flow.mmd"
            code, output, error = self.run_cli(
                ["nodeweave", "generate", str(graph), "--output", str(graph_output)]
            )
            self.assertEqual(code, 0, error)
            self.assertIn("flowchart TB", graph_output.read_text(encoding="utf-8"))

            # CiteLedger can list an empty local ledger as JSON.
            ledger = root / "empty-ledger.json"
            code, output, error = self.run_cli(
                ["citeledger", "--ledger", str(ledger), "list"]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output), [])

            # AccessLens reports accessibility findings as a failed audit.
            inaccessible = root / "inaccessible.html"
            inaccessible.write_text("<img src='photo.png'>", encoding="utf-8")
            code, output, error = self.run_cli(["accesslens", "audit", str(inaccessible)])
            self.assertEqual(code, 1, error)
            self.assertFalse(json.loads(output)["passed"])

            # PreShipCheck returns structured failed checks for incomplete metadata.
            incomplete = root / "release.json"
            incomplete.write_text("{}", encoding="utf-8")
            code, output, error = self.run_cli(
                ["preshipcheck", "check", str(incomplete), "--root", str(root)]
            )
            self.assertEqual(code, 1, error)
            self.assertFalse(json.loads(output)["ready"])

            # IncidentFlow supports readable Markdown as well as JSON.
            incident = root / "incident.json"
            incident.write_text(
                json.dumps(
                    {
                        "id": "INC-2",
                        "title": "Queue delay",
                        "severity": "SEV3",
                        "started_at": "2026-01-02T10:00:00Z",
                        "events": [
                            {"timestamp": "2026-01-02T10:05:00Z", "description": "Detected"}
                        ],
                    }
                ),
                encoding="utf-8",
            )
            code, output, error = self.run_cli(["incidentflow", "report", str(incident)])
            self.assertEqual(code, 0, error)
            self.assertIn("# Queue delay", output)

            # NoteHarbor exposes list, get, and delete operations.
            vault = root / "noteharbor"
            code, _, error = self.run_cli(
                ["noteharbor", "--vault", str(vault), "create", "note-one", "One", "--content", "Body"]
            )
            self.assertEqual(code, 0, error)
            code, output, error = self.run_cli(["noteharbor", "--vault", str(vault), "list"])
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output), ["note-one"])
            code, output, error = self.run_cli(["noteharbor", "--vault", str(vault), "get", "note-one"])
            self.assertEqual(code, 0, error)
            self.assertIn("Body", output)
            code, _, error = self.run_cli(["noteharbor", "--vault", str(vault), "delete", "note-one"])
            self.assertEqual(code, 0, error)

            # HashFetch verifies a caller-transferred file and lists updated job state.
            queue = root / "hashfetch"
            code, output, error = self.run_cli(
                ["hashfetch", "--queue", str(queue), "enqueue", "https://example.com/data.bin", "data.bin"]
            )
            self.assertEqual(code, 0, error)
            job_id = json.loads(output)["id"]
            local_file = root / "download.bin"
            local_file.write_bytes(b"verified payload")
            code, output, error = self.run_cli(
                ["hashfetch", "--queue", str(queue), "verify-file", job_id, str(local_file)]
            )
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)["status"], "verified")
            code, output, error = self.run_cli(["hashfetch", "--queue", str(queue), "list"])
            self.assertEqual(code, 0, error)
            self.assertEqual(json.loads(output)[0]["status"], "verified")

            # CueSmith exports CSV to a caller-selected path.
            clip_spec = root / "clip-list.json"
            clip_spec.write_text(
                json.dumps(
                    {
                        "source": "demo.mp4",
                        "clips": [
                            {
                                "title": "Intro",
                                "start_seconds": 0,
                                "end_seconds": 4,
                                "score": 0.8,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            csv_output = root / "highlights.csv"
            code, output, error = self.run_cli(
                ["cuesmith", "export", str(clip_spec), "--format", "csv", "--output", str(csv_output)]
            )
            self.assertEqual(code, 0, error)
            self.assertIn("Intro", csv_output.read_text(encoding="utf-8"))



if __name__ == "__main__":
    unittest.main()
