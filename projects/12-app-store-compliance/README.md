# ReleaseGuard

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Preflight app metadata, semantic version, platform, HTTPS privacy/support URLs, changelog, and local artifact path.

## Functional MVP

The first working implementation is available in [release_guard.py](../../cheeku_infinity/workspaces/release_guard.py). Its isolated regression tests are available in [test_release_guard.py](../../tests/workspaces/test_release_guard.py).

**Python API:** cheeku_infinity.workspaces.release_guard.validate_release

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Call validate_release(manifest, repository_root) and inspect each named check.

## Limitations

This is a release-readiness aid, not legal advice, store approval, code signing, or an app publisher.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_release_guard.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
