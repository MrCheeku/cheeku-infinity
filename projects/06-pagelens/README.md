# PageLens

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Extract page title, visible text, and normalized HTTP(S) links from supplied HTML.

## Functional MVP

The first working implementation is available in [websift.py](../../cheeku_infinity/workspaces/websift.py). Its isolated regression tests are available in [test_websift.py](../../tests/workspaces/test_websift.py).

**Python API:** cheeku_infinity.workspaces.websift.extract_html

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Call extract_html(html_string, base_url) and consume the title, text, and links fields.

## Limitations

HTML is supplied by the caller. The MVP performs no network requests, crawling, browser execution, or login.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_websift.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
