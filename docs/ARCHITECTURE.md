# Architecture

CHEEKU INFINITY is a first-party workspace. Its registry resolves project IDs to folders inside this repository; it does not fetch, clone, proxy or redirect to external project repositories.

## Components

1. **Registry** — stable IDs, names, internal paths, types and domain metadata.
2. **CLI** — list, filter, inspect and open local workspace documentation.
3. **Project workspaces** — sixteen independent folders with their own specifications, implementation, tests and documentation.
4. **Validation** — path containment checks ensure registry paths remain inside the repository.

## Data flow

~~~text
User
 |
CHEEKU INFINITY CLI / Android browser
 |
First-party workspace registry
 |
Internal project folder
 |
Project implementation and documentation
~~~

A workspace entry does not imply that all planned functionality is complete. Each project must pass its own tests before being described as implemented or stable.

## Security design

Future project integrations must be opt-in, permission-scoped, inspectable and cancellable. Network access, file writes, subprocess execution and destructive operations must have explicit boundaries. Security tooling must default to authorized, non-invasive use.
