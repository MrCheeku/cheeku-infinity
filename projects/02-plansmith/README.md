# ForgeFlow

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Engineering task plans with validated task states, progress summaries, and JSON persistence.

## Functional MVP

The first working implementation is available in [forgeflow.py](../../cheeku_infinity/workspaces/forgeflow.py). Its isolated regression tests are available in [test_forgeflow.py](../../tests/workspaces/test_forgeflow.py).

**Python API:** cheeku_infinity.workspaces.forgeflow.starter_plan

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Create a plan with starter_plan(name, titles), update it with transition(task_id, state), then save/load JSON.

## Limitations

This MVP manages plans and task states; it does not execute tests, edit source files, or automate a development agent.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_forgeflow.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
