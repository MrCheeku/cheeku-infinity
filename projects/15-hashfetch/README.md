# FetchNest

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Track HTTPS download jobs and verify caller-transferred local files with SHA-256 before importing them into a managed folder.

## Functional MVP

The first working implementation is available in [fetch_nest.py](../../cheeku_infinity/workspaces/fetch_nest.py). Its isolated regression tests are available in [test_fetch_nest.py](../../tests/workspaces/test_fetch_nest.py).

**Python API:** cheeku_infinity.workspaces.fetch_nest.DownloadQueue

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Use DownloadQueue(folder).enqueue(url, filename, expected_sha256), then verify_local_file(job_id, local_file).

## Limitations

The MVP does not download network data itself. A separate transfer client must perform the download; redirects, retries, and protocol adapters are future work.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_fetch_nest.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
