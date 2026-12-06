# InterfaceSmith

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Check supplied HTML for common accessibility issues involving image alt text, form labels, duplicate IDs, links, and heading order.

## Functional MVP

The first working implementation is available in [interface_smith.py](../../cheeku_infinity/workspaces/interface_smith.py). Its isolated regression tests are available in [test_interface_smith.py](../../tests/workspaces/test_interface_smith.py).

**Python API:** cheeku_infinity.workspaces.interface_smith.audit_html

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Call audit_html(html) and inspect its passed flag and issue list.

## Limitations

These are static heuristics, not a full WCAG conformance audit or replacement for assistive-technology testing.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_interface_smith.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
