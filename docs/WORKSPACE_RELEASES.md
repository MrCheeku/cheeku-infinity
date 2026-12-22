# Workspace Test and Release Process

CHEEKU INFINITY maintains a unified Python distribution and sixteen separately buildable workspace distributions. Each workspace package is generated from its canonical module; maintainers do not edit a duplicate source copy.

## Local package build

Install build tooling and list the package registry:

~~~bash
python -m pip install build twine
python scripts/build_workspace_package.py --list
~~~

Validate a workspace/version pair before starting a release. The same preflight runs automatically at the start of both manual release workflows:

~~~bash
python scripts/build_workspace_package.py --workspace sentinel-audit --version 0.1.0 --validate-only
~~~

The preflight checks the workspace ID against `packages/workspaces.json` and accepts only numeric `MAJOR.MINOR.PATCH` versions. Workflow dispatch values are passed through environment variables rather than interpolated into shell source.

The package registry itself, the copied repository license, and each registered source, test, and README path must resolve to a regular file inside the checked-out repository. Paths must use canonical repository-relative forward-slash notation. Absolute paths, traversal segments, Windows-style paths, and symbolic links in any path component are rejected. The builder repeats the selected workspace path checks immediately before running its tests or copying its source into a distribution.

Build one distribution after its focused tests pass:

~~~bash
python scripts/build_workspace_package.py --workspace sentinel-audit --version 0.1.0 --output-dir dist/sentinel-audit --run-tests
python -m twine check dist/sentinel-audit/*
~~~

Each package includes:
- a distinct cheeku-infinity-<workspace-id> distribution name
- a distinct cheeku_infinity_<workspace> import package
- its own semantic version
- the canonical implementation module copied into the wheel/sdist at build time
- a focused README and the repository MIT license

## CI package matrix

The Build Independent Workspace Packages GitHub Actions workflow creates one job per workspace. Each job runs the workspace tests, builds a wheel and source archive, checks package metadata with Twine, and uploads its artifacts.

The main CI matrix continues to run the complete repository tests and coverage gate on Python 3.10, 3.11, 3.12, and 3.13.

## Independent GitHub Releases

Use Actions → Publish Workspace GitHub Release. Select a workspace, enter its package version, and keep prerelease enabled for initial releases. The workflow reruns focused tests, rebuilds and validates the package, then attaches the wheel and source archive to a GitHub Release.

Tag format: workspace-<workspace-id>-v<major>.<minor>.<patch>

The workflow requires Contents write permission and cannot publish if a tag/release of the same name already exists.

## PyPI

PyPI publishing is deliberately not enabled by this repository change. Before adding an OIDC publishing job, the owner must create or claim every PyPI project and configure a PyPI Trusted Publisher matching the repository and workflow. Do not create or commit long-lived API tokens.

## Quality policy

- Tests are necessary but do not certify production readiness.
- Maintain workspace-specific tests, documented APIs, and versioned changelogs.
- Review dependency and license changes before adding third-party runtime dependencies.
- Document platform and integration prerequisites before enabling credentials or network actions.
- Do not mark a workspace production-ready until its operational, security, privacy, and rollback requirements have been reviewed.
