# IncidentFlow

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Create timezone-aware incident timelines and export structured data or Markdown post-incident reports.

## Functional MVP

The first working implementation is available in [ops_compass.py](../../cheeku_infinity/workspaces/ops_compass.py). Its isolated regression tests are available in [test_ops_compass.py](../../tests/workspaces/test_ops_compass.py).

**Python API:** cheeku_infinity.workspaces.ops_compass.Incident

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Create Incident(...), add_event(description, timestamp, actor), and call report_markdown().

## Limitations

This MVP is a local incident record helper; it does not connect to monitoring, alerting, or ticketing systems.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_ops_compass.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
