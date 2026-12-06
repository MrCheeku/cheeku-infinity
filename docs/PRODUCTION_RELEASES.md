# Production Hardening, Integrations, and Independent Releases

## Current release model

CHEEKU INFINITY has one unified distribution and sixteen independently buildable workspace distributions. Each workspace package is generated directly from its canonical module in cheeku_infinity/. No duplicate source copy is maintained.

The builder reads packages/workspaces.json and creates a temporary conventional Python package with:
- a distinct distribution name, cheeku-infinity-<workspace-id>
- a distinct import package, cheeku_infinity_<workspace>
- independent semantic versioning
- canonical source copied into that distribution
- the repository license and a focused package README

Build one package locally:

~~~bash
python -m pip install build twine
python scripts/build_workspace_package.py --list
python scripts/build_workspace_package.py --workspace sentinel-audit --version 0.1.0 --output-dir dist/sentinel-audit --run-tests
python -m twine check dist/sentinel-audit/*
~~~

Build all sixteen packages in GitHub Actions with Build Independent Workspace Packages. Its matrix executes each focused test, creates a wheel and source archive, checks the metadata, and stores artifacts.

## GitHub Releases

Open Actions, select Publish Workspace GitHub Release, and run the workflow. Select a workspace and package version. It runs the focused tests, builds the independent wheel and source archive, verifies the distributions, and attaches both files to a separately tagged GitHub Release.

Release tag format:

workspace-<workspace-id>-v<major>.<minor>.<patch>

Releases are prerelease by default. A maintainer may choose a stable release only after reviewing the public API, changelog, license, and compatibility. The workflow requires repository Contents write permission.

## PyPI publishing

The repository does not assume PyPI credentials or create long-lived API tokens. Before PyPI publishing is enabled, the owner must:
1. Create or claim each cheeku-infinity-* project on PyPI.
2. Configure a PyPI Trusted Publisher for this repository and the release workflow.
3. Verify project name, owner, license metadata, and version policy.
4. Add a separate OIDC-based publish job using pypa/gh-action-pypi-publish.
5. Test the first release as a prerelease on TestPyPI.

Until those steps are completed, GitHub Releases are the supported distribution channel. No claim is made that these packages have already been published to PyPI.

## Platform integration boundaries

- GitHub Actions provides multi-version CI, a sixteen-package build matrix, and selected workspace releases.
- GitHub Releases is the first independent package distribution platform.
- Android remains a source-only catalogue companion. APK publishing remains disabled; no signing key or store credential is introduced.
- Network-facing workspaces do not silently fetch content. WebSift parses caller-supplied HTML; FetchNest verifies a caller-transferred local file.
- External model runtimes and cloud services remain opt-in integrations requiring explicit credentials, tested adapters, and provider-specific security review.

## Production hardening checklist

Passing automated tests is necessary but not sufficient for production readiness. Each workspace still needs:
- a documented public API and compatibility policy
- adversarial and boundary-value test coverage
- dependency and license review
- structured logging and actionable error handling
- platform-specific integration tests
- operational monitoring and release/rollback procedures
- user-facing security and privacy review before accepting sensitive data

Use each workspace README for its own limitations. The lifecycle status remains MVP until those requirements are met.
