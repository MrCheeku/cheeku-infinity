# Workspace Test and Release Process

The workspaces ship as part of the unified CHEEKU INFINITY Python distribution. They are not advertised as sixteen independently published packages.

## Quality gates

1. Each workspace has a focused test module under tests/workspaces/.
2. Run python -m pytest -q tests/workspaces during local development.
3. Run python -m pytest -q for the full repository suite.
4. CI runs the full coverage gate on Python 3.10, 3.11, 3.12, and 3.13.
5. Update the workspace README and changelog before preparing a release candidate.

## Manual source bundle

Open Actions, select Release Workspace, choose a workspace ID, and provide a bundle version. The workflow runs the selected workspace's focused tests and then creates a ZIP containing that module, its README, its focused test, and a manifest.json file. Download the artifact from the completed workflow run.

## Release policy

- The main CHEEKU INFINITY release remains the source of truth for the unified Python package.
- Workspace source bundles are traceable source artifacts, not independent binary products.
- Do not publish an independent package until it has stable APIs, isolated dependency metadata, license review, and a compatibility policy.
- Do not mark an MVP production-ready solely because unit tests pass.
