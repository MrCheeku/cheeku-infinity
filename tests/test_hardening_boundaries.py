import json
import math
from pathlib import Path

import pytest

from cheeku_infinity.workspaces import atlas_desk, fetch_nest, forgeflow, ops_compass, pulse_research, sentinel_audit
from cheeku_infinity.workspaces.atlas_desk import Vault
from cheeku_infinity.workspaces.clip_smith import Clip, EditDecisionList
from cheeku_infinity.workspaces.commandfoundry import build_parser, validate_spec
from cheeku_infinity.workspaces.edgepilot import Upstream, generate_config
from cheeku_infinity.workspaces.fetch_nest import DownloadQueue
from cheeku_infinity.workspaces.forgeflow import Plan, Task, starter_plan
from cheeku_infinity.workspaces.graphcraft import Edge, Node, render_flowchart
from cheeku_infinity.workspaces.interface_smith import audit_html
from cheeku_infinity.workspaces.ops_compass import Incident
from cheeku_infinity.workspaces.pulse_research import EvidenceLedger, validate_evidence
from cheeku_infinity.workspaces.release_guard import validate_release
from cheeku_infinity.workspaces.sentinel_audit import scan_directory
from cheeku_infinity.workspaces.tensorbridge import benchmark, rank_benchmarks
from cheeku_infinity.workspaces.tinymind_lab import validate_jsonl
from cheeku_infinity.workspaces.websift import extract_html, normalize_link


def test_sentinel_audit_rejects_bad_limits_and_skips_oversized_or_binary(tmp_path):
    with pytest.raises(ValueError):
        scan_directory(tmp_path, max_files=0)
    with pytest.raises(ValueError):
        scan_directory(tmp_path, max_findings=0)
    (tmp_path / "huge.txt").write_bytes(b"x" * (sentinel_audit.MAX_FILE_BYTES + 1))
    (tmp_path / "binary.dat").write_bytes(b"\xff\xfe\xfa")
    assert scan_directory(tmp_path) == []


def test_sentinel_audit_stops_after_finding_limit_and_respects_skipped_dirs(tmp_path):
    (tmp_path / "one.txt").write_text('api_key = "1234567890abcdef"\npassword="1234567890abcdef"\n')
    (tmp_path / "two.txt").write_text('token = "1234567890abcdef"\n')
    hidden = tmp_path / ".venv"
    hidden.mkdir()
    (hidden / "secret.txt").write_text('password="1234567890abcdef"')
    assert len(scan_directory(tmp_path, max_findings=1)) == 1
    assert len(scan_directory(tmp_path)) == 3


def test_forgeflow_covers_validation_transition_and_bad_files(tmp_path, monkeypatch):
    with pytest.raises(ValueError):
        Plan("", []).validate()
    with pytest.raises(ValueError):
        Plan("demo", [Task("", "title")]).validate()
    with pytest.raises(ValueError):
        Plan("demo", [Task("id", "")]).validate()
    with pytest.raises(ValueError):
        Plan("demo", ["not-a-task"]).validate()
    plan = starter_plan("demo", ["A"])
    with pytest.raises(ValueError):
        plan.transition("T001", "finished")
    with pytest.raises(KeyError):
        plan.transition("missing", "done")
    with pytest.raises(ValueError):
        starter_plan("demo", "not-list")
    monkeypatch.setattr(forgeflow, "MAX_TASKS", 1)
    with pytest.raises(ValueError):
        starter_plan("demo", ["A", "B"])
    path = tmp_path / "broken.json"
    path.write_text("not-json")
    with pytest.raises(ValueError, match="parse plan"):
        Plan.load(path)
    path.write_text(json.dumps({"schema_version": 1, "project": "x", "tasks": [{"id": "x"}]}))
    with pytest.raises(ValueError, match="invalid task"):
        Plan.load(path)
    with pytest.raises(ValueError, match="exactly"):
        path.write_text(json.dumps({"schema_version": 1, "project": "x", "tasks": [], "extra": 1}))
        Plan.load(path)


def test_commandfoundry_rejects_all_invalid_schema_shapes_and_builds_parser():
    bad_specs = [
        [],
        {"name": 1, "arguments": []},
        {"arguments": [{}]},
        {"arguments": [1]},
        {"arguments": [{"name": "--x", "help": 1}]},
        {"arguments": [{"name": "--x", "required": "yes"}]},
        {"arguments": [{"name": "--x", "type": "boolean", "required": True}]},
        {"arguments": [{"name": "--x", "choices": "no"}]},
        {"arguments": [{"name": "--x", "choices": [True]}]},
        {"arguments": [{"name": "--x", "default": 4}]},
        {"arguments": [{"name": "--x", "type": "integer", "default": True}]},
        {"arguments": [{"name": "--x", "type": "number", "default": "NaN"}]},
        {"arguments": [{"name": "--x", "type": "boolean", "default": "true"}]},
        {"arguments": [{"name": "--x", "choices": ["a"], "default": "b"}]},
        {"arguments": [{"name": "--x", "choices": []}]},
        {"arguments": [{"name": "--help"}]},
    ]
    for spec in bad_specs:
        with pytest.raises(ValueError):
            validate_spec(spec)
    with pytest.raises(ValueError, match="100"):
        validate_spec({"arguments": [{"name": f"--arg-{n}"} for n in range(101)]})
    parser = build_parser({"name": "safe-cli", "description": "Example",
                           "arguments": [{"name": "--value", "type": "number", "default": 1.5}]})
    assert parser.parse_args([]).value == 1.5


def test_edgepilot_covers_dns_ipv6_and_invalid_input():
    result = generate_config("EXAMPLE.com", [Upstream("2001:4860:4860::8888", 443)])
    assert "example.com" in result and "[2001:4860:4860::8888]:443" in result
    invalid = [
        ("bad..example", [Upstream("example.net")], 80, "10m"),
        ("localhost", [Upstream("example.net")], 80, "10m"),
        ("example.com", [Upstream("bad host")], 80, "10m"),
        ("example.com", [Upstream("localhost")], 80, "10m"),
        ("example.com", [Upstream("224.0.0.1")], 80, "10m"),
        ("example.com", ["not-upstream"], 80, "10m"),
        ("example.com", [Upstream("example.net", True)], 80, "10m"),
        ("example.com", [Upstream("example.net")], 80, "0m"),
        ("example.com", [Upstream("example.net")], 80, " 10m"),
    ]
    for args in invalid:
        with pytest.raises(ValueError):
            generate_config(*args)
    with pytest.raises(ValueError):
        generate_config("example.com", [Upstream("example.net")] * 65)


def test_fetch_nest_rejects_invalid_queue_data_paths_and_existing_targets(tmp_path, monkeypatch):
    queue = DownloadQueue(tmp_path / "queue")
    invalid_urls = [
        "https://user:pass@example.com/x", "https://example.com:bad/x",
        "https://example", "https://foo..bar/x", "https://224.0.0.1/x",
        "https://169.254.1.2/x", "https://example.com/\n",
    ]
    for url in invalid_urls:
        with pytest.raises(ValueError):
            queue.enqueue(url, "safe.bin")
    for filename in ("../bad", "C:\\\\temp.exe", "CON", "NUL.txt", "trailing.", "trailing "):
        with pytest.raises(ValueError):
            queue.enqueue("https://example.com/file", filename)
    with pytest.raises(ValueError):
        queue.enqueue("https://example.com/file", "x.bin", "not-hash")
    data_file = queue.file
    data_file.write_text("broken")
    with pytest.raises(ValueError, match="invalid JSON"):
        queue.list()
    data_file.write_text(json.dumps([{"id": "x", "url": "https://example.com/a",
                                     "filename": "../bad", "expected_sha256": None}]))
    with pytest.raises(ValueError, match="Filename"):
        queue.list()
    data_file.unlink()
    item = queue.enqueue("https://example.com/file", "file.bin")
    source = tmp_path / "source.bin"
    source.write_bytes(b"good")
    (queue.downloads / "file.bin").write_bytes(b"existing")
    with pytest.raises(FileExistsError):
        queue.verify_local_file(item["id"], source)
    (queue.downloads / "file.bin").unlink()
    monkeypatch.setattr(fetch_nest, "MAX_BYTES", 1)
    with pytest.raises(ValueError, match="regular file smaller"):
        queue.verify_local_file(item["id"], source)
    monkeypatch.setattr(fetch_nest, "MAX_BYTES", 100)
    monkeypatch.setattr(fetch_nest, "MAX_JOBS", 1)
    queue.enqueue("https://example.com/other", "other.bin")
    with pytest.raises(ValueError, match="limited"):
        queue.enqueue("https://example.com/third", "third.bin")


def test_pulse_research_validates_all_record_fields_and_corrupt_storage(tmp_path, monkeypatch):
    invalid = [
        ("", "https://example.com", None, None, ""),
        ("x" * (pulse_research.MAX_CLAIM + 1), "https://example.com", None, None, ""),
        ("claim", "https://user:pass@example.com", None, None, ""),
        ("claim", "https://example.com:bad", None, None, ""),
        ("claim", "javascript:alert(1)", None, None, ""),
        ("claim", "https://example.com", "not-date", None, ""),
        ("claim", "https://example.com", 123, None, ""),
        ("claim", "https://example.com", None, "bad-date", ""),
        ("claim", "https://example.com", None, None, "x" * (pulse_research.MAX_TITLE + 1)),
    ]
    for args in invalid:
        with pytest.raises(ValueError):
            validate_evidence(*args)
    path = tmp_path / "evidence.json"
    ledger = EvidenceLedger(path)
    path.write_text("{broken")
    with pytest.raises(ValueError, match="invalid JSON"):
        ledger.list()
    path.write_text(json.dumps({"not": "list"}))
    with pytest.raises(ValueError, match="invalid record list"):
        ledger.list()
    path.write_text(json.dumps([{"claim": 3, "source_url": "https://example.com"}]))
    with pytest.raises(ValueError, match="invalid record"):
        ledger.list()
    path.unlink()
    monkeypatch.setattr(pulse_research, "MAX_RECORDS", 1)
    ledger.add("one", "https://example.com/1")
    with pytest.raises(ValueError, match="limited"):
        ledger.add("two", "https://example.com/2")


def test_atlas_desk_rejects_bad_paths_metadata_sizes_and_missing_files(tmp_path, monkeypatch):
    vault = Vault(tmp_path / "notes")
    with pytest.raises(ValueError):
        vault.create("../x", "title", "text")
    with pytest.raises(ValueError):
        vault.create("bad-title", "", "text")
    with pytest.raises(ValueError):
        vault.create("note", "title", "x" * (atlas_desk.MAX_NOTE_BYTES + 1))
    with pytest.raises(ValueError):
        vault.create("note", "title", "text", "not-tags")
    with pytest.raises(ValueError):
        vault.create("note", "title", "text", [1])
    with pytest.raises(ValueError):
        vault.create("note", "title", "text", ["bad tag"])
    monkeypatch.setattr(atlas_desk, "MAX_NOTES", 0)
    with pytest.raises(ValueError, match="limited"):
        vault.create("note", "title", "text")
    monkeypatch.setattr(atlas_desk, "MAX_NOTES", 10)
    with pytest.raises(KeyError):
        vault.get("missing")
    with pytest.raises(KeyError):
        vault.delete("missing")
    with pytest.raises(ValueError):
        vault.search("x" * 501)
    with pytest.raises(ValueError):
        vault.search(123)
    vault.create("oversized", "large", "ok")
    (vault.root / "oversized.md").write_text("x" * (atlas_desk.MAX_NOTE_BYTES + 4097))
    with pytest.raises(ValueError, match="read limit"):
        vault.get("oversized")


def test_ops_compass_covers_timestamp_metadata_and_event_limits(monkeypatch):
    for args in [
        ("../bad", "Title", "SEV1", "2026-01-01T10:00:00Z"),
        ("INC", "", "SEV1", "2026-01-01T10:00:00Z"),
        ("INC", "x" * 201, "SEV1", "2026-01-01T10:00:00Z"),
        ("INC", "Title", "SEV9", "2026-01-01T10:00:00Z"),
        ("INC", "Title", "SEV1", "not-a-time"),
        ("INC", "Title", "SEV1", "2026-01-01T10:00:00"),
    ]:
        with pytest.raises(ValueError):
            Incident(*args)
    incident = Incident("INC-8", "Title", "SEV1", "2026-01-01T10:00:00Z", status="resolved")
    with pytest.raises(ValueError):
        incident.add_event("", "2026-01-01T10:01:00Z")
    with pytest.raises(ValueError):
        incident.add_event("message", "2026-01-01T10:01:00Z", actor="x" * 121)
    with pytest.raises(ValueError):
        incident.add_event("message", "bad-time")
    monkeypatch.setattr(ops_compass, "MAX_EVENTS", 0)
    with pytest.raises(ValueError, match="limited"):
        incident.add_event("message", "2026-01-01T10:01:00Z")
    with pytest.raises(ValueError):
        Incident("INC", "Title", "SEV1", "2026-01-01T10:00:00Z", events=[1])


def test_tensorbridge_and_clip_smith_reject_bad_structures():
    for result in (None, [], {"x": None}):
        with pytest.raises((TypeError, ValueError)):
            rank_benchmarks(result)
    for args in ((lambda: None, -1, 1), (lambda: None, 0, 0), (lambda: None, True, 1)):
        with pytest.raises(ValueError):
            benchmark(args[0], warmups=args[1], repetitions=args[2])
    with pytest.raises(ValueError):
        Clip("x" * 201, 0, 1).validate()
    with pytest.raises(ValueError):
        EditDecisionList("x" * 4097, []).to_json()


def test_websift_rejects_malformed_and_nonprintable_urls():
    for base in ("https://example.com:bad", "https://user:pass@example.com", "ftp://example.com"):
        with pytest.raises(ValueError):
            normalize_link(base, "/x")
    assert normalize_link("https://example.com", "//user:pass@example.net/path") is None
    assert normalize_link("https://example.com", "mailto:test@example.com") is None
    with pytest.raises(TypeError, match="string"):
        extract_html(123, "https://example.com")


def test_graphcraft_rejects_invalid_shapes_and_long_labels():
    with pytest.raises(ValueError):
        render_flowchart("not-list", [])
    with pytest.raises(ValueError):
        render_flowchart([Node("A", "x" * 1001)], [])
    with pytest.raises(ValueError):
        render_flowchart([Node("A", "A")], [Edge("A", "A", "x" * 1001)])
    with pytest.raises(ValueError):
        render_flowchart([Node("A", "A")], [Edge("A", "B")])
