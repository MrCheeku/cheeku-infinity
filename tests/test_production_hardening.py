import json
import math
from pathlib import Path

import pytest

from cheeku_infinity.agentdock import ManifestError, Registry, validate_manifest
from cheeku_infinity.workspaces.atlas_desk import Vault
from cheeku_infinity.workspaces.clip_smith import Clip, EditDecisionList
from cheeku_infinity.workspaces.commandfoundry import validate_spec
from cheeku_infinity.workspaces.edgepilot import Upstream, generate_config
from cheeku_infinity.workspaces.fetch_nest import DownloadQueue
from cheeku_infinity.workspaces.forgeflow import Plan, starter_plan
from cheeku_infinity.workspaces.graphcraft import Edge, Node, render_flowchart
from cheeku_infinity.workspaces.interface_smith import audit_html
from cheeku_infinity.workspaces.ops_compass import Incident
from cheeku_infinity.workspaces.pulse_research import EvidenceLedger, validate_evidence
from cheeku_infinity.workspaces.release_guard import validate_release
from cheeku_infinity.workspaces.sentinel_audit import scan_directory
from cheeku_infinity.workspaces.tensorbridge import benchmark, rank_benchmarks
from cheeku_infinity.workspaces.tinymind_lab import validate_jsonl
from cheeku_infinity.workspaces.websift import extract_html, normalize_link


def test_sentinel_audit_enforces_file_ceiling_and_skips_symlink(tmp_path):
    (tmp_path / "one.txt").write_text("ordinary file")
    (tmp_path / "two.txt").write_text("ordinary file")
    with pytest.raises(ValueError, match="file scan limit"):
        scan_directory(tmp_path, max_files=1)
    external = tmp_path.parent / "external-secret.txt"
    external.write_text('password = "1234567890abcdef"')
    link = tmp_path / "linked.txt"
    try:
        link.symlink_to(external)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")
    assert all(item.path != "linked.txt" for item in scan_directory(tmp_path))


def test_forgeflow_rejects_invalid_and_oversized_plan_files(tmp_path):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps({"schema_version": True, "project": "demo", "tasks": []}))
    with pytest.raises(ValueError, match="schema"):
        Plan.load(path)
    path.write_text(" " * 2_000_001)
    with pytest.raises(ValueError, match="byte limit"):
        Plan.load(path)
    with pytest.raises(ValueError):
        starter_plan("demo", [""])


def test_commandfoundry_rejects_reserved_option_invalid_kind_and_bad_default():
    for spec in (
        {"arguments": [{"name": "--help"}]},
        {"arguments": [{"name": "--mode", "type": []}]},
        {"arguments": [{"name": "--mode", "choices": ["safe"], "default": "unsafe"}]},
        {"arguments": [{"name": "--flag", "type": "boolean", "required": True}]},
    ):
        with pytest.raises(ValueError):
            validate_spec(spec)


def test_tinymind_lab_bounds_rows_and_error_output(tmp_path):
    data = tmp_path / "training.jsonl"
    data.write_text('not json\nalso not json\n{"text":"valid"}\n', encoding="utf-8")
    report = validate_jsonl(data, max_errors=1)
    assert len(report.errors) == 1 and report.errors_truncated
    with pytest.raises(ValueError, match="row limit"):
        validate_jsonl(data, max_rows=2)


def test_websift_rejects_credentials_and_large_html():
    with pytest.raises(ValueError):
        normalize_link("https://user:pass@example.com", "/path")
    with pytest.raises(ValueError, match="byte limit"):
        extract_html("<p>" + ("x" * 5_000_000) + "</p>", "https://example.com")


def test_edgepilot_rejects_local_and_unspecified_hosts():
    with pytest.raises(ValueError):
        generate_config("example.com", [Upstream("0.0.0.0")])
    with pytest.raises(ValueError):
        generate_config("localhost", [Upstream("127.0.0.1")])
    with pytest.raises(ValueError):
        generate_config("example.com", [Upstream("127.0.0.1")], listen_port=True)


def test_tensorbridge_rejects_noncallables_and_nonfinite_results():
    with pytest.raises(TypeError):
        benchmark("not callable")
    with pytest.raises(ValueError):
        benchmark(lambda: None, warmups=1001)
    with pytest.raises(ValueError):
        rank_benchmarks({"infinite": {"median_ms": math.inf}})


def test_graphcraft_rejects_untyped_edges_and_excessive_nodes():
    with pytest.raises(ValueError):
        render_flowchart([Node("A", "A")], [Edge([], "A")])
    with pytest.raises(ValueError):
        render_flowchart([Node(f"N{i}", str(i)) for i in range(501)], [])


def test_pulse_research_rejects_date_order_and_oversized_ledger(tmp_path):
    with pytest.raises(ValueError):
        validate_evidence("claim", "https://example.com", "2026-02-01", "2026-01-01")
    path = tmp_path / "ledger.json"
    path.write_text(" " * 20_000_001, encoding="utf-8")
    with pytest.raises(ValueError, match="size limit"):
        EvidenceLedger(path).list()


def test_interface_smith_checks_aria_label_references_and_size_limit():
    result = audit_html('<input aria-labelledby="missing"><span id="known">Label</span>')
    assert any(issue["rule"] == "form-label" for issue in result["issues"])
    with pytest.raises(ValueError, match="byte limit"):
        audit_html(" " * 2_000_001)


def test_release_guard_rejects_symlinked_artifacts(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    outside = tmp_path / "outside.apk"
    outside.write_bytes(b"apk")
    link = root / "artifact.apk"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")
    manifest = {
        "app_name": "Demo", "version": "1.0.0", "platform": "android",
        "privacy_policy_url": "https://example.com/privacy",
        "support_url": "https://example.com/help", "changelog": "Test", "artifact": "artifact.apk",
    }
    result = validate_release(manifest, root)
    assert not result["ready"]
    assert next(item for item in result["checks"] if item["name"] == "artifact")["passed"] is False


def test_ops_compass_normalizes_multiline_markdown_fields():
    incident = Incident("INC-1", "API\n# outage", "SEV2", "2026-01-01T10:00:00Z")
    incident.add_event("Line one\n- injected list item", "2026-01-01T10:01:00Z")
    report = incident.report_markdown()
    assert "# API \\# outage" in report
    assert "Line one - injected list item" in report


def test_atlas_desk_rejects_symlink_note_and_unsafe_tag(tmp_path):
    vault = Vault(tmp_path / "vault")
    outside = tmp_path / "outside.md"
    outside.write_text("private")
    link = vault.root / "linked.md"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")
    with pytest.raises(ValueError, match="symbolic link"):
        vault.get("linked")
    with pytest.raises(ValueError, match="Invalid tag"):
        vault.create("note", "Title", "content", ("bad tag",))


def test_fetch_nest_rejects_local_and_private_hosts_and_windows_paths(tmp_path):
    queue = DownloadQueue(tmp_path / "queue")
    for url in ("https://localhost/file", "https://127.0.0.1/file", "https://192.168.1.10/file",
                "https://host.local/file"):
        with pytest.raises(ValueError):
            queue.enqueue(url, "file.bin")
    with pytest.raises(ValueError):
        queue.enqueue("https://example.com/file", r"..\\evil.exe")


def test_clip_smith_rejects_nan_and_infinite_values():
    with pytest.raises(ValueError):
        Clip("NaN", 0, 1, math.nan).validate()
    with pytest.raises(ValueError):
        Clip("Infinity", 0, math.inf).validate()
    with pytest.raises(ValueError):
        EditDecisionList("video.mp4", [object()]).to_json()


def test_agentdock_rejects_boolean_schema_version_and_symlink_manifest(tmp_path):
    data = {
        "schema_version": True, "id": "sample", "name": "Sample", "version": "1.0.0",
        "description": "Description", "author": "Owner", "permissions": [],
    }
    with pytest.raises(ManifestError, match="schema_version"):
        validate_manifest(data)

    registry = Registry(tmp_path / "registry")
    source = tmp_path / "manifest.json"
    source.write_text(json.dumps({**data, "schema_version": 1}), encoding="utf-8")
    registry.add(source)
    manifest_path = registry.extensions_dir / "sample.json"
    external = tmp_path / "external.json"
    external.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    manifest_path.unlink()
    try:
        manifest_path.symlink_to(external)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available on this platform.")
    with pytest.raises(ValueError):
        registry.get("sample")
