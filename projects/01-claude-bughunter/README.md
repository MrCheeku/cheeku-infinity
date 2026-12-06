# Sentinel Audit

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Read-only local source scanner for common credential assignments, AWS access-key patterns, and private-key markers.

## Functional MVP

The first working implementation is available in [sentinel_audit.py](../../cheeku_infinity/workspaces/sentinel_audit.py). Its isolated regression tests are available in [test_sentinel_audit.py](../../tests/workspaces/test_sentinel_audit.py).

**Python API:** cheeku_infinity.workspaces.sentinel_audit.scan_directory

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Use scan_directory(path) to inspect an authorized local source directory. Findings include file, line, rule, and a redacted excerpt.

## Limitations

No files are changed. This MVP is a pattern scanner, not a complete secret-detection engine; review findings manually.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_sentinel_audit.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
