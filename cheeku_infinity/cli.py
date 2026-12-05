"""Command-line interface for the first-party CHEEKU INFINITY workspace."""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .catalog import PROJECTS, PROJECT_BY_ID, workspace_path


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
    if not readme.is_file():
        print(f"Workspace documentation missing: {readme}", file=sys.stderr)
        return 1
    print(readme.read_text(encoding="utf-8"))
    return 0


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

    return parser


def doctor_check() -> int:
    missing = []
    for item in PROJECTS:
        try:
            path = workspace_path(item["id"])
        except (KeyError, ValueError):
            missing.append(item["id"])
            continue
        if not path.is_dir() or not (path / "README.md").is_file():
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
