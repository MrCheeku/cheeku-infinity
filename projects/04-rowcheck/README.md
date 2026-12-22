# TinyMind Lab

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Validate JSONL training datasets, detect malformed rows and normalized duplicate text, and measure character lengths.

## Functional MVP

The first working implementation is available in [tinymind_lab.py](../../cheeku_infinity/workspaces/tinymind_lab.py). Its isolated regression tests are available in [test_tinymind_lab.py](../../tests/workspaces/test_tinymind_lab.py).

**Python API:** cheeku_infinity.workspaces.tinymind_lab.validate_jsonl

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Call validate_jsonl(dataset_path) and inspect the returned DatasetReport.

## Limitations

This is a data-quality utility, not an LLM trainer or model runtime. It has no PyTorch or GPU dependency.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_tinymind_lab.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
