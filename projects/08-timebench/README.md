# TensorBridge

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Measure callable latency with warm-up iterations, repeated samples, aggregate statistics, and median-based ranking.

## Functional MVP

The first working implementation is available in [tensorbridge.py](../../cheeku_infinity/workspaces/tensorbridge.py). Its isolated regression tests are available in [test_tensorbridge.py](../../tests/workspaces/test_tensorbridge.py).

**Python API:** cheeku_infinity.workspaces.tensorbridge.benchmark

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Call benchmark(function, warmups=1, repetitions=5), then rank records with rank_benchmarks(results).

## Limitations

The MVP benchmarks Python callables; hardware acceleration and framework-specific model inference adapters are future work.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_tensorbridge.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
