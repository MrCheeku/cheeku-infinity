"""Command-line interface for the first-party CHEEKU INFINITY workspace."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .catalog import PROJECTS, PROJECT_BY_ID, workspace_path
from .agentdock import Registry, ManifestError, load_manifest


def cmd_list(args: argparse.Namespace) -> int:
    items = PROJECTS
    if args.kind:
        items = [item for item in items if item["kind"] == args.kind]
    if args.domain:
        query = args.domain.casefold()
        items = [item for item in items if query in item["domain"].casefold()]
    if args.json:
        print(json.dumps(items, indent=2))
        return 0
    print(f"CHEEKU INFINITY v{__version__} — {len(items)} first-party workspaces\n")
    print(f"{'ID':<20} {'TYPE':<13} {'DOMAIN':<29} PROJECT")
    print("-" * 90)
    for item in items:
        print(f"{item['id']:<20} {item['kind']:<13} {item['domain']:<29} {item['name']}")
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    item = PROJECT_BY_ID.get(args.project)
    if item is None:
        print(f"Unknown workspace: {args.project}", file=sys.stderr)
        return 2
    print(f"{item['name']} ({item['id']})")
    print(f"Type: {item['kind']}")
    print(f"Domain: {item['domain']}")
    print(f"Description: {item['description']}")
    print(f"Workspace: {workspace_path(item['id'])}")
    print(f"Status: {item['status']}")
    return 0


def cmd_open(args: argparse.Namespace) -> int:
    item = PROJECT_BY_ID.get(args.project)
    if item is None:
        print(f"Unknown workspace: {args.project}", file=sys.stderr)
        return 2
    path = workspace_path(item["id"])
    readme = path / "README.md"
    if readme.is_symlink():
        print(f"Workspace documentation cannot be a symbolic link: {readme}", file=sys.stderr)
        return 1
    if not readme.is_file():
        print(f"Workspace documentation missing: {readme}", file=sys.stderr)
        return 1
    try:
        documentation = readme.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"Unable to read workspace documentation: {exc}", file=sys.stderr)
        return 1
    print(documentation)
    return 0



def cmd_permitdock(args: argparse.Namespace) -> int:
    """Manage local extension manifests and explicit permission grants."""
    try:
        registry = Registry(args.store)
        operation = args.permitdock_command
        if operation == "validate":
            manifest = load_manifest(args.manifest)
            print(f"Valid manifest: {manifest.id} ({manifest.version})")
            print("No extension code was installed or executed.")
        elif operation == "add":
            manifest = registry.add(args.manifest)
            print(f"Registered {manifest.id} ({manifest.version}).")
            print("Only its manifest was stored; no extension code was installed or executed.")
        elif operation == "list":
            items = registry.list_extensions()
            if args.json:
                print(json.dumps(items, indent=2))
            elif not items:
                print("No PermitDock extensions are registered.")
            else:
                print(f"{'ID':<24} {'VERSION':<12} NAME")
                print("-" * 70)
                for item in items:
                    print(f"{item['id']:<24} {item['version']:<12} {item['name']}")
        elif operation == "inspect":
            item = registry.inspect(args.extension_id)
            print(f"{item['name']} ({item['id']})")
            print(f"Version: {item['version']}")
            print(f"Author: {item['author']}")
            print(f"Description: {item['description']}")
            print("Declared permissions: " + (", ".join(item["permissions"]) or "none"))
            print("Granted permissions: " + (", ".join(item["granted_permissions"]) or "none"))
        elif operation == "grant":
            registry.grant(args.extension_id, args.permission)
            print(f"Recorded consent: {args.extension_id} -> {args.permission}")
        elif operation == "revoke":
            registry.revoke(args.extension_id, args.permission)
            print(f"Revoked consent: {args.extension_id} -> {args.permission}")
        elif operation == "remove":
            registry.remove(args.extension_id)
            print(f"Removed {args.extension_id} and its permission grants.")
        return 0
    except (ManifestError, ValueError, OSError, KeyError) as exc:
        print(f"PermitDock error: {exc}", file=sys.stderr)
        return 2


def _read_json_file(path: str) -> object:
    """Read a user-supplied JSON document without following a symbolic link."""
    source = Path(path).expanduser()
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"JSON input must be a regular file: {source}")
    try:
        return json.loads(source.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read JSON input {source}: {exc}") from exc


def _print_json(value: object) -> None:
    print(json.dumps(value, indent=2, ensure_ascii=False))


def cmd_keysweep(args: argparse.Namespace) -> int:
    from dataclasses import asdict

    from .workspaces.sentinel_audit import scan_directory

    findings = scan_directory(
        args.path,
        max_files=args.max_files,
        max_findings=args.max_findings,
    )
    rows = [asdict(item) for item in findings]
    if args.json:
        _print_json({"finding_count": len(rows), "findings": rows})
    else:
        print(f"KeySweep: {len(rows)} finding(s)")
        for item in rows:
            print(
                f"{item['path']}:{item['line']}  "
                f"{item['rule']}  {item['excerpt']}"
            )
    return 0


def cmd_plansmith(args: argparse.Namespace) -> int:
    from .workspaces.forgeflow import Plan, Task, starter_plan

    operation = args.plansmith_command
    if operation == "create":
        plan = starter_plan(args.project, args.task)
        plan.save(args.path)
        _print_json({"saved": args.path, "project": plan.project, "progress": plan.progress()})
        return 0

    plan = Plan.load(args.path)
    if operation == "validate":
        _print_json({"valid": True, "project": plan.project, "task_count": len(plan.tasks)})
    elif operation == "progress":
        _print_json({"project": plan.project, "progress": plan.progress()})
    elif operation == "transition":
        plan.transition(args.task_id, args.state)
        plan.save(args.path)
        _print_json({"saved": args.path, "task_id": args.task_id, "state": args.state})
    elif operation == "add-task":
        if any(task.id == args.task_id for task in plan.tasks):
            raise ValueError(f"Task ID already exists: {args.task_id}")
        plan.tasks.append(Task(args.task_id, args.title, args.state))
        plan.save(args.path)
        _print_json({"saved": args.path, "task_id": args.task_id})
    return 0


def cmd_argcraft(args: argparse.Namespace) -> int:
    from .workspaces.commandfoundry import build_parser

    spec = _read_json_file(args.spec)
    parser = build_parser(spec)
    if args.argcraft_command == "validate":
        _print_json({"valid": True, "argument_count": len(spec["arguments"])})
    elif args.argcraft_command == "generate":
        print(parser.format_help(), end="")
    else:
        parsed = parser.parse_args(args.arguments)
        _print_json(vars(parsed))
    return 0


def cmd_rowcheck(args: argparse.Namespace) -> int:
    from dataclasses import asdict

    from .workspaces.tinymind_lab import validate_jsonl

    report = validate_jsonl(
        args.path,
        text_field=args.text_field,
        max_characters=args.max_characters,
    )
    _print_json(asdict(report))
    return 0 if report.invalid_rows == 0 else 1


def cmd_pagelens(args: argparse.Namespace) -> int:
    from .workspaces.websift import extract_html

    source = Path(args.html).expanduser()
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"HTML input must be a regular file: {source}")
    html = source.read_text(encoding="utf-8")
    _print_json(extract_html(html, args.base_url))
    return 0


def cmd_proxypilot(args: argparse.Namespace) -> int:
    from .workspaces.edgepilot import Upstream, generate_config

    upstreams = []
    for entry in args.upstream:
        host, separator, port_text = entry.rpartition(":")
        if not separator or not host or not port_text.isdigit():
            raise ValueError(f"Upstream must use HOST:PORT format: {entry}")
        if host.startswith("[") and host.endswith("]"):
            host = host[1:-1]
        upstreams.append(Upstream(host, int(port_text)))
    config = generate_config(
        args.server_name,
        upstreams,
        listen_port=args.listen_port,
        body_limit=args.body_limit,
    )
    if args.output:
        destination = Path(args.output).expanduser()
        if destination.is_symlink():
            raise ValueError("Refusing to overwrite a symbolic-link output path.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(config, encoding="utf-8")
        print(f"NGINX configuration written to {destination}")
    else:
        print(config, end="")
    return 0


def cmd_timebench(args: argparse.Namespace) -> int:
    from .workspaces.tensorbridge import benchmark, rank_benchmarks

    if args.timebench_command == "rank":
        results = _read_json_file(args.results)
        _print_json(
            [
                {"name": name, "median_ms": median}
                for name, median in rank_benchmarks(results)
            ]
        )
        return 0

    import hashlib

    payload = args.payload
    if args.operation == "sha256":
        def operation():
            return hashlib.sha256(payload.encode("utf-8")).hexdigest()
    elif args.operation == "json":
        def operation():
            return json.loads(payload)
        operation()
    else:
        def operation():
            return payload.encode("utf-8")
    result = benchmark(
        operation,
        warmups=args.warmups,
        repetitions=args.repetitions,
    )
    _print_json({"operation": args.operation, **result})
    return 0


def cmd_nodeweave(args: argparse.Namespace) -> int:
    from .workspaces.graphcraft import Edge, Node, render_flowchart

    spec = _read_json_file(args.spec)
    if not isinstance(spec, dict) or not isinstance(spec.get("nodes"), list) or not isinstance(
        spec.get("edges"), list
    ):
        raise ValueError("Graph spec must contain nodes and edges arrays.")
    nodes = [Node(**item) for item in spec["nodes"]]
    edges = [Edge(**item) for item in spec["edges"]]
    diagram = render_flowchart(nodes, edges, direction=spec.get("direction", "TB"))
    if args.output:
        destination = Path(args.output).expanduser()
        if destination.is_symlink():
            raise ValueError("Refusing to overwrite a symbolic-link output path.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(diagram, encoding="utf-8")
        print(f"Mermaid diagram written to {destination}")
    else:
        print(diagram, end="")
    return 0


def cmd_citeledger(args: argparse.Namespace) -> int:
    from .workspaces.pulse_research import EvidenceLedger

    ledger = EvidenceLedger(args.ledger)
    if args.citeledger_command == "list":
        _print_json(ledger.list())
    else:
        row = ledger.add(
            args.claim,
            args.source_url,
            published_on=args.published_on,
            retrieved_on=args.retrieved_on,
            title=args.title,
        )
        _print_json(row)
    return 0


def cmd_accesslens(args: argparse.Namespace) -> int:
    from .workspaces.interface_smith import audit_html

    source = Path(args.html).expanduser()
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"HTML input must be a regular file: {source}")
    result = audit_html(source.read_text(encoding="utf-8"))
    _print_json(result)
    return 0 if result["passed"] else 1


def cmd_preshipcheck(args: argparse.Namespace) -> int:
    from .workspaces.release_guard import validate_release

    manifest = _read_json_file(args.manifest)
    result = validate_release(manifest, args.root)
    _print_json(result)
    return 0 if result["ready"] else 1


def cmd_incidentflow(args: argparse.Namespace) -> int:
    from .workspaces.ops_compass import Incident

    spec = _read_json_file(args.spec)
    if not isinstance(spec, dict):
        raise ValueError("Incident input must be a JSON object.")
    allowed = {"id", "title", "severity", "started_at", "status"}
    incident = Incident(**{key: spec[key] for key in allowed if key in spec})
    for item in spec.get("events", []):
        if not isinstance(item, dict):
            raise ValueError("Every incident event must be a JSON object.")
        incident.add_event(
            item.get("description"),
            item.get("timestamp"),
            item.get("actor", "unknown"),
        )
    if args.json:
        _print_json(incident.to_dict())
    else:
        print(incident.report_markdown(), end="")
    return 0


def cmd_noteharbor(args: argparse.Namespace) -> int:
    from .workspaces.atlas_desk import Vault

    vault = Vault(args.vault)
    operation = args.noteharbor_command
    if operation == "list":
        _print_json(vault.list_ids())
    elif operation == "create":
        _print_json(vault.create(args.note_id, args.title, args.content, args.tags))
    elif operation == "get":
        print(vault.get(args.note_id), end="")
    elif operation == "search":
        _print_json(vault.search(args.query))
    elif operation == "delete":
        vault.delete(args.note_id)
        _print_json({"deleted": args.note_id})
    return 0


def cmd_hashfetch(args: argparse.Namespace) -> int:
    from .workspaces.fetch_nest import DownloadQueue

    queue = DownloadQueue(args.queue)
    operation = args.hashfetch_command
    if operation == "list":
        _print_json(queue.list())
    elif operation == "enqueue":
        _print_json(queue.enqueue(args.url, args.filename, args.sha256))
    else:
        _print_json(queue.verify_local_file(args.job_id, args.source))
    return 0


def cmd_cuesmith(args: argparse.Namespace) -> int:
    from .workspaces.clip_smith import Clip, EditDecisionList

    spec = _read_json_file(args.spec)
    if not isinstance(spec, dict) or not isinstance(spec.get("clips"), list):
        raise ValueError("Clip spec must contain a clips array.")
    clips = [Clip(**item) for item in spec["clips"]]
    edit_list = EditDecisionList(spec.get("source", ""), clips)
    content = edit_list.to_csv() if args.format == "csv" else edit_list.to_json()
    if args.output:
        destination = Path(args.output).expanduser()
        if destination.is_symlink():
            raise ValueError("Refusing to overwrite a symbolic-link output path.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
        print(f"CueSmith {args.format.upper()} export written to {destination}")
    else:
        print(content, end="")
    return 0


def cmd_browse(_args: argparse.Namespace) -> int:
    """Offer a simple interactive menu for discovering and opening workspaces."""
    print("\nCHEEKU INFINITY — Workspace Browser")
    print("Enter a number to inspect a workspace, or q to quit.")

    while True:
        print()
        for index, item in enumerate(PROJECTS, start=1):
            print(f"{index:>2}. {item['name']:<16} {item['domain']}")
        try:
            choice = input("\nSelect workspace: ").strip().casefold()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice in {"q", "quit", "exit"}:
            return 0
        if not choice.isdigit() or not 1 <= int(choice) <= len(PROJECTS):
            print(f"Enter a number from 1 to {len(PROJECTS)}, or q to quit.")
            continue

        item = PROJECTS[int(choice) - 1]
        print(f"\n{item['name']} ({item['id']})")
        print(f"Domain: {item['domain']}")
        print(f"Type: {item['kind']}")
        print(f"Description: {item['description']}")
        print(f"Folder: {item['path']}")
        try:
            action = input("[o] Open README  [b] Back  [q] Quit: ").strip().casefold()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if action in {"q", "quit", "exit"}:
            return 0
        if action in {"o", "open"}:
            cmd_open(argparse.Namespace(project=item["id"]))
        elif action not in {"", "b", "back"}:
            print("Choose o, b, or q.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cheeku-infinity",
        description="Explore original software workspaces created for CHEEKU INFINITY."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    listing = sub.add_parser("list", help="List first-party workspaces")
    listing.add_argument("--kind", choices=("skill", "tool", "application"))
    listing.add_argument("--domain")
    listing.add_argument("--json", action="store_true")
    listing.set_defaults(handler=cmd_list)

    info = sub.add_parser("info", help="Show workspace details")
    info.add_argument("project")
    info.set_defaults(handler=cmd_info)

    open_cmd = sub.add_parser("open", help="Print a workspace's own documentation")
    open_cmd.add_argument("project")
    open_cmd.set_defaults(handler=cmd_open)

    browse = sub.add_parser("browse", help="Navigate workspaces with an interactive terminal menu")
    browse.set_defaults(handler=cmd_browse)

    doctor = sub.add_parser("doctor", help="Check the local workspace registry")
    doctor.set_defaults(handler=lambda _args: doctor_check())

    permitdock = sub.add_parser("permitdock", help="Manage local coding-agent extension manifests")
    permitdock.add_argument("--store", help="Optional PermitDock data directory")
    agent_sub = permitdock.add_subparsers(dest="permitdock_command", required=True)

    validate = agent_sub.add_parser("validate", help="Validate an extension manifest")
    validate.add_argument("manifest")
    validate.set_defaults(handler=cmd_permitdock)

    add = agent_sub.add_parser("add", help="Register a manifest without running extension code")
    add.add_argument("manifest")
    add.set_defaults(handler=cmd_permitdock)

    listing = agent_sub.add_parser("list", help="List registered extension manifests")
    listing.add_argument("--json", action="store_true")
    listing.set_defaults(handler=cmd_permitdock)

    inspect = agent_sub.add_parser("inspect", help="Inspect an extension and its permission grants")
    inspect.add_argument("extension_id")
    inspect.set_defaults(handler=cmd_permitdock)

    for action in ("grant", "revoke"):
        permission_action = agent_sub.add_parser(action, help=f"{action.title()} a declared permission")
        permission_action.add_argument("extension_id")
        permission_action.add_argument("permission", choices=(
            "workspace.read", "workspace.write", "network.access", "process.execute"
        ))
        permission_action.set_defaults(handler=cmd_permitdock)

    remove = agent_sub.add_parser("remove", help="Remove a manifest and its grants")
    remove.add_argument("extension_id")
    remove.set_defaults(handler=cmd_permitdock)

    # Each workspace exposes a direct, scriptable command.
    sentinel = sub.add_parser("keysweep", help="Scan a local folder for exposed secrets")
    sentinel_sub = sentinel.add_subparsers(dest="keysweep_command", required=True)
    scan = sentinel_sub.add_parser("scan", help="Scan local files and redact all detected secrets")
    scan.add_argument("path")
    scan.add_argument("--max-files", type=int, default=100_000)
    scan.add_argument("--max-findings", type=int, default=10_000)
    scan.add_argument("--json", action="store_true")
    scan.set_defaults(handler=cmd_keysweep)

    forgeflow = sub.add_parser("plansmith", help="Create and manage engineering task plans")
    forge_sub = forgeflow.add_subparsers(dest="plansmith_command", required=True)
    create_plan = forge_sub.add_parser("create", help="Create a task plan")
    create_plan.add_argument("path")
    create_plan.add_argument("--project", required=True)
    create_plan.add_argument("--task", action="append", default=[])
    create_plan.set_defaults(handler=cmd_plansmith)
    for name, help_text in (
        ("validate", "Validate a saved task plan"),
        ("progress", "Show task-state counts"),
    ):
        command = forge_sub.add_parser(name, help=help_text)
        command.add_argument("path")
        command.set_defaults(handler=cmd_plansmith)
    transition = forge_sub.add_parser("transition", help="Change a task state")
    transition.add_argument("path")
    transition.add_argument("task_id")
    transition.add_argument("state", choices=("todo", "in_progress", "blocked", "done"))
    transition.set_defaults(handler=cmd_plansmith)
    add_task = forge_sub.add_parser("add-task", help="Append a task to a saved plan")
    add_task.add_argument("path")
    add_task.add_argument("task_id")
    add_task.add_argument("title")
    add_task.add_argument("--state", choices=("todo", "in_progress", "blocked", "done"), default="todo")
    add_task.set_defaults(handler=cmd_plansmith)

    commandfoundry = sub.add_parser("argcraft", help="Validate and run declarative CLI specs")
    foundry_sub = commandfoundry.add_subparsers(dest="argcraft_command", required=True)
    for name, help_text in (
        ("validate", "Validate a command specification"),
        ("generate", "Generate argparse help from a specification"),
    ):
        command = foundry_sub.add_parser(name, help=help_text)
        command.add_argument("spec")
        command.set_defaults(handler=cmd_argcraft)
    parse_spec = foundry_sub.add_parser("parse", help="Parse arguments using a generated parser")
    parse_spec.add_argument("spec")
    parse_spec.add_argument("arguments", nargs=argparse.REMAINDER)
    parse_spec.set_defaults(handler=cmd_argcraft)

    tinymind = sub.add_parser("rowcheck", help="Validate JSONL training datasets")
    tiny_sub = tinymind.add_subparsers(dest="rowcheck_command", required=True)
    validate_data = tiny_sub.add_parser("validate", help="Validate a JSONL dataset and report statistics")
    validate_data.add_argument("path")
    validate_data.add_argument("--text-field", default="text")
    validate_data.add_argument("--max-characters", type=int, default=32_000)
    validate_data.set_defaults(handler=cmd_rowcheck)

    websift = sub.add_parser("pagelens", help="Extract content from saved HTML without network requests")
    websift_sub = websift.add_subparsers(dest="pagelens_command", required=True)
    extract = websift_sub.add_parser("extract", help="Extract title, visible text and safe links")
    extract.add_argument("html")
    extract.add_argument("--base-url", required=True)
    extract.set_defaults(handler=cmd_pagelens)

    edgepilot = sub.add_parser("proxypilot", help="Generate validated NGINX reverse-proxy configs")
    edge_sub = edgepilot.add_subparsers(dest="proxypilot_command", required=True)
    generate_proxy = edge_sub.add_parser("generate", help="Generate an NGINX reverse-proxy configuration")
    generate_proxy.add_argument("--server-name", required=True)
    generate_proxy.add_argument("--upstream", action="append", required=True, metavar="HOST:PORT")
    generate_proxy.add_argument("--listen-port", type=int, default=80)
    generate_proxy.add_argument("--body-limit", default="10m")
    generate_proxy.add_argument("--output")
    generate_proxy.set_defaults(handler=cmd_proxypilot)

    tensorbridge = sub.add_parser("timebench", help="Benchmark callables and rank results")
    tensor_sub = tensorbridge.add_subparsers(dest="timebench_command", required=True)
    benchmark_cmd = tensor_sub.add_parser("benchmark", help="Benchmark a built-in micro-operation")
    benchmark_cmd.add_argument("--operation", choices=("sha256", "json", "encode"), default="sha256")
    benchmark_cmd.add_argument("--payload", default="CHEEKU INFINITY")
    benchmark_cmd.add_argument("--warmups", type=int, default=1)
    benchmark_cmd.add_argument("--repetitions", type=int, default=5)
    benchmark_cmd.set_defaults(handler=cmd_timebench)
    rank_cmd = tensor_sub.add_parser("rank", help="Rank saved benchmark results by median latency")
    rank_cmd.add_argument("results")
    rank_cmd.set_defaults(handler=cmd_timebench)

    graphcraft = sub.add_parser("nodeweave", help="Generate Mermaid diagrams from structured data")
    graph_sub = graphcraft.add_subparsers(dest="nodeweave_command", required=True)
    generate_graph = graph_sub.add_parser("generate", help="Generate a Mermaid flowchart")
    generate_graph.add_argument("spec")
    generate_graph.add_argument("--output")
    generate_graph.set_defaults(handler=cmd_nodeweave)

    pulseresearch = sub.add_parser("citeledger", help="Manage a local claim and source evidence ledger")
    pulseresearch.add_argument("--ledger", default="evidence.json")
    pulse_sub = pulseresearch.add_subparsers(dest="citeledger_command", required=True)
    pulse_add = pulse_sub.add_parser("add", help="Add a claim with its source and dates")
    pulse_add.add_argument("--claim", required=True)
    pulse_add.add_argument("--source-url", required=True)
    pulse_add.add_argument("--published-on")
    pulse_add.add_argument("--retrieved-on")
    pulse_add.add_argument("--title", default="")
    pulse_add.set_defaults(handler=cmd_citeledger)
    pulse_list = pulse_sub.add_parser("list", help="List recorded evidence")
    pulse_list.set_defaults(handler=cmd_citeledger)

    interfacesmith = sub.add_parser("accesslens", help="Run accessibility checks on local HTML")
    interface_sub = interfacesmith.add_subparsers(dest="accesslens_command", required=True)
    audit = interface_sub.add_parser("audit", help="Check labels, alt text, links and headings")
    audit.add_argument("html")
    audit.set_defaults(handler=cmd_accesslens)

    releaseguard = sub.add_parser("preshipcheck", help="Validate an app release manifest and artifact")
    release_sub = releaseguard.add_subparsers(dest="preshipcheck_command", required=True)
    check_release = release_sub.add_parser("check", help="Run a release-readiness preflight")
    check_release.add_argument("manifest")
    check_release.add_argument("--root", default=".")
    check_release.set_defaults(handler=cmd_preshipcheck)

    opscompass = sub.add_parser("incidentflow", help="Build incident timeline and postmortem reports")
    ops_sub = opscompass.add_subparsers(dest="incidentflow_command", required=True)
    report = ops_sub.add_parser("report", help="Generate a report from an incident JSON file")
    report.add_argument("spec")
    report.add_argument("--json", action="store_true")
    report.set_defaults(handler=cmd_incidentflow)

    atlasdesk = sub.add_parser("noteharbor", help="Manage a local Markdown note vault")
    atlasdesk.add_argument("--vault", default=str(Path.home() / ".cheeku-infinity" / "atlasdesk"))
    atlas_sub = atlasdesk.add_subparsers(dest="noteharbor_command", required=True)
    atlas_list = atlas_sub.add_parser("list", help="List note IDs")
    atlas_list.set_defaults(handler=cmd_noteharbor)
    atlas_create = atlas_sub.add_parser("create", help="Create a Markdown note")
    atlas_create.add_argument("note_id")
    atlas_create.add_argument("title")
    atlas_create.add_argument("--content", required=True)
    atlas_create.add_argument("--tags", nargs="*", default=[])
    atlas_create.set_defaults(handler=cmd_noteharbor)
    atlas_get = atlas_sub.add_parser("get", help="Print one note")
    atlas_get.add_argument("note_id")
    atlas_get.set_defaults(handler=cmd_noteharbor)
    atlas_search = atlas_sub.add_parser("search", help="Search note contents")
    atlas_search.add_argument("query")
    atlas_search.set_defaults(handler=cmd_noteharbor)
    atlas_delete = atlas_sub.add_parser("delete", help="Delete a note")
    atlas_delete.add_argument("note_id")
    atlas_delete.set_defaults(handler=cmd_noteharbor)

    fetchnest = sub.add_parser("hashfetch", help="Manage HTTPS download jobs and verify local files")
    fetchnest.add_argument("--queue", default=str(Path.home() / ".cheeku-infinity" / "fetchnest"))
    fetch_sub = fetchnest.add_subparsers(dest="hashfetch_command", required=True)
    fetch_enqueue = fetch_sub.add_parser("enqueue", help="Add an HTTPS transfer job")
    fetch_enqueue.add_argument("url")
    fetch_enqueue.add_argument("filename")
    fetch_enqueue.add_argument("--sha256")
    fetch_enqueue.set_defaults(handler=cmd_hashfetch)
    fetch_list = fetch_sub.add_parser("list", help="List queued and verified jobs")
    fetch_list.set_defaults(handler=cmd_hashfetch)
    fetch_verify = fetch_sub.add_parser("verify-file", help="Verify and import a transferred local file")
    fetch_verify.add_argument("job_id")
    fetch_verify.add_argument("source")
    fetch_verify.set_defaults(handler=cmd_hashfetch)

    clipsmith = sub.add_parser("cuesmith", help="Export timestamped highlight candidates as an edit list")
    clip_sub = clipsmith.add_subparsers(dest="cuesmith_command", required=True)
    clip_export = clip_sub.add_parser("export", help="Export a JSON clip spec to JSON or CSV")
    clip_export.add_argument("spec")
    clip_export.add_argument("--format", choices=("json", "csv"), default="json")
    clip_export.add_argument("--output")
    clip_export.set_defaults(handler=cmd_cuesmith)

    return parser


def doctor_check() -> int:
    missing = []
    for item in PROJECTS:
        try:
            path = workspace_path(item["id"])
        except (KeyError, ValueError):
            missing.append(item["id"])
            continue
        readme = path / "README.md"
        if not path.is_dir() or readme.is_symlink() or not readme.is_file():
            missing.append(item["id"])
    if missing:
        print("Incomplete workspaces: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"OK: all {len(PROJECTS)} first-party workspace folders are present.")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except (OSError, UnicodeError, ValueError, TypeError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
