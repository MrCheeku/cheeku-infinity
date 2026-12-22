# PulseResearch

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Store claims alongside source URLs, publication dates, retrieval dates, and titles in a local evidence ledger.

## Functional MVP

The first working implementation is available in [pulse_research.py](../../cheeku_infinity/workspaces/pulse_research.py). Its isolated regression tests are available in [test_pulse_research.py](../../tests/workspaces/test_pulse_research.py).

**Python API:** cheeku_infinity.workspaces.pulse_research.EvidenceLedger

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Create EvidenceLedger(path), then call add(claim, source_url, published_on, retrieved_on, title).

## Limitations

The ledger does not browse, verify claims, or score source credibility. Researchers remain responsible for source review.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_pulse_research.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
