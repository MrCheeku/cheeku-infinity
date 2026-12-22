# Architecture

CHEEKU INFINITY is a first-party Python workspace suite. The catalogue maps stable project IDs to internal workspace folders. The installed Python distribution contains independent MVP modules under cheeku_infinity/workspaces/.

## Components

1. **Registry** — stable IDs, names, internal paths, types, domains, and lifecycle status.
2. **CLI** — list, filter, inspect, and open local workspace documentation.
3. **Workspace modules** — fifteen new first-party MVP modules plus the PermitDock registry, each with a narrow responsibility.
4. **Focused tests** — one test module per workspace under tests/workspaces/, in addition to the PermitDock tests.
5. **Release workflow** — a manual, workspace-scoped source bundle after focused tests pass.
6. **Validation** — the root JSON catalogue, Python registry, and Android asset catalogue are kept synchronized.

## Data flow

~~~text
User / Developer
    |
Python API or CLI
    |
Independent workspace module
    |
Project-focused automated tests
    |
Reviewed source bundle / unified package
~~~

## Security boundaries

- KeySweep is read-only and scans local files only.
- PageLens parses HTML supplied by the caller; it makes no network requests.
- HashFetch tracks HTTPS jobs and verifies a locally transferred file; downloading is delegated to a separate transfer client.
- PermitDock stores extension metadata and consent; it does not execute extension code.
- PreShipCheck validates metadata and local artifact paths; it does not sign or publish applications.
- File-backed workspaces restrict writes to their configured storage roots.
- These MVPs are not a substitute for production security review or operational testing.
