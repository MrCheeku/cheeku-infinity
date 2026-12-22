# GraphCraft

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Generate Mermaid flowchart source from validated nodes and edges.

## Functional MVP

The first working implementation is available in [graphcraft.py](../../cheeku_infinity/workspaces/graphcraft.py). Its isolated regression tests are available in [test_graphcraft.py](../../tests/workspaces/test_graphcraft.py).

**Python API:** cheeku_infinity.workspaces.graphcraft.render_flowchart

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Create Node and Edge values, then call render_flowchart(nodes, edges, direction='TB').

## Limitations

The MVP emits Mermaid text only. Rendering images, editor integration, and advanced diagram families are not included.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_graphcraft.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
