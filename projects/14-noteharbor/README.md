# NoteHarbor

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Create and search local Markdown notes using safe IDs, tags, list, read, and delete operations.

## Functional MVP

The first working implementation is available in [atlas_desk.py](../../cheeku_infinity/workspaces/atlas_desk.py). Its isolated regression tests are available in [test_atlas_desk.py](../../tests/workspaces/test_atlas_desk.py).

**Python API:** cheeku_infinity.workspaces.atlas_desk.Vault

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Use Vault(folder).create(id, title, content, tags), then list_ids(), search(), get(), or delete().

## Limitations

This is a local note vault, not a collaborative document editor or a full replacement for large knowledge-management apps.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_atlas_desk.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
