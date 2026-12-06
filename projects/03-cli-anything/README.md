# CommandFoundry

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Generate Python argparse parsers from a validated declarative argument specification.

## Functional MVP

The first working implementation is available in [commandfoundry.py](../../cheeku_infinity/workspaces/commandfoundry.py). Its isolated regression tests are available in [test_commandfoundry.py](../../tests/workspaces/test_commandfoundry.py).

**Python API:** cheeku_infinity.workspaces.commandfoundry.build_parser

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Define a spec with an arguments array and call build_parser(spec).parse_args(argv).

## Limitations

The MVP supports string, integer, number, boolean, defaults, required options, and choices. It does not generate native binaries.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_commandfoundry.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
