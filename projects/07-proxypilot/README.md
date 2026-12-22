# ProxyPilot

**Part of [CHEEKU INFINITY](../../README.md)** · First-party workspace

## Purpose

Generate a basic NGINX reverse-proxy configuration after validating hostnames, ports, and size limits.

## Functional MVP

The first working implementation is available in [edgepilot.py](../../cheeku_infinity/workspaces/edgepilot.py). Its isolated regression tests are available in [test_edgepilot.py](../../tests/workspaces/test_edgepilot.py).

**Python API:** cheeku_infinity.workspaces.edgepilot.generate_config

## Requirements

- Python 3.10+
- Install the repository with python -m pip install -e ".[dev]"
- No additional runtime dependencies.

## Usage

Use generate_config(server_name, [Upstream(host, port)]) to produce the config text.

## Limitations

The MVP validates generated text but does not install, reload, or test an NGINX service. Review configuration before deployment.

## Tests

Run this workspace's focused tests:

~~~bash
python -m pytest -q tests/workspaces/test_edgepilot.py
~~~

Run all workspace-focused tests:

~~~bash
python -m pytest -q tests/workspaces
~~~

## Release

Changes pass through the repository CI. Use Actions → Release Workspace to run this workspace's focused tests and prepare a versioned source bundle. The workspace is currently shipped as part of the unified CHEEKU INFINITY Python distribution, not as a separate package.
