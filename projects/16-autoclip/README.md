# ClipSmith

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Manage timestamped video highlight candidates and export edit-decision lists as JSON and CSV.

## Functional MVP

The first working implementation is available in [clip_smith.py](../../cheeku_infinity/workspaces/clip_smith.py). Its isolated regression tests are available in [test_clip_smith.py](../../tests/workspaces/test_clip_smith.py).

**Python API:** cheeku_infinity.workspaces.clip_smith.EditDecisionList

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Create Clip records and call EditDecisionList(source, clips).to_json() or to_csv().

## Limitations

The MVP manages edit metadata; it does not decode, render, transcode, or publish video files.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_clip_smith.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
