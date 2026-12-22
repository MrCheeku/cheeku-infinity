"""Command-line interface for the first-party CHEEKU INFINITY workspace."""
from __future__ import annotations

import argparse
import json
import sys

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



def cmd_agentdock(args: argparse.Namespace) -> int:
    """Manage local extension manifests and explicit permission grants."""
    try:
        registry = Registry(args.store)
        operation = args.agentdock_command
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
                print("No AgentDock extensions are registered.")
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
        print(f"AgentDock error: {exc}", file=sys.stderr)
        return 2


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

    doctor = sub.add_parser("doctor", help="Check the local workspace registry")
    doctor.set_defaults(handler=lambda _args: doctor_check())

    agentdock = sub.add_parser("agentdock", help="Manage local coding-agent extension manifests")
    agentdock.add_argument("--store", help="Optional AgentDock data directory")
    agent_sub = agentdock.add_subparsers(dest="agentdock_command", required=True)

    validate = agent_sub.add_parser("validate", help="Validate an extension manifest")
    validate.add_argument("manifest")
    validate.set_defaults(handler=cmd_agentdock)

    add = agent_sub.add_parser("add", help="Register a manifest without running extension code")
    add.add_argument("manifest")
    add.set_defaults(handler=cmd_agentdock)

    listing = agent_sub.add_parser("list", help="List registered extension manifests")
    listing.add_argument("--json", action="store_true")
    listing.set_defaults(handler=cmd_agentdock)

    inspect = agent_sub.add_parser("inspect", help="Inspect an extension and its permission grants")
    inspect.add_argument("extension_id")
    inspect.set_defaults(handler=cmd_agentdock)

    for action in ("grant", "revoke"):
        permission_action = agent_sub.add_parser(action, help=f"{action.title()} a declared permission")
        permission_action.add_argument("extension_id")
        permission_action.add_argument("permission", choices=(
            "workspace.read", "workspace.write", "network.access", "process.execute"
        ))
        permission_action.set_defaults(handler=cmd_agentdock)

    remove = agent_sub.add_parser("remove", help="Remove a manifest and its grants")
    remove.add_argument("extension_id")
    remove.set_defaults(handler=cmd_agentdock)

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
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
