# PermitDock

**Part of [CHEEKU INFINITY](../../README.md)** · Created by Mr.Cheeku

PermitDock is a first-party, editor-agnostic registry for coding-agent extension manifests. It gives each extension a stable identity and records explicit user consent for declared permissions.

## Current implementation

**Working MVP**

- Validate versioned JSON manifests against a strict schema.
- Register and list local extension metadata.
- Inspect declared and granted permissions.
- Grant and revoke only permissions declared by an extension.
- Keep an append-only JSON Lines audit trail of registry and consent changes.
- Store data locally under ~/.cheeku-infinity/permitdock by default.
- Support a custom data directory for testing or isolated use.

**Important boundary:** PermitDock currently stores metadata and consent records only. It does not download, install, import, or execute extension code. A permission grant is a record of user consent, not a security certification or sandbox.

## Requirements

- Python 3.10+
- No third-party runtime dependencies

## Manifest format

See [the example manifest](examples/hello-world.json).

Required fields:

| Field | Meaning |
|---|---|
| schema_version | Manifest schema version; currently 1 |
| id | Stable lowercase extension ID |
| name | Human-readable extension name |
| version | Numeric MAJOR.MINOR.PATCH version |
| description | Short purpose statement |
| author | Publisher or maintainer |
| permissions | Explicit list of requested capabilities |

Supported permission identifiers are workspace.read, workspace.write, network.access, and process.execute. Unknown or duplicate permissions are rejected.

## Usage

Run these commands from the CHEEKU INFINITY repository root.

Validate a manifest without registering it:

~~~bash
cheeku-infinity permitdock validate projects/05-permitdock/examples/hello-world.json
~~~

Register a manifest:

~~~bash
cheeku-infinity permitdock add projects/05-permitdock/examples/hello-world.json
~~~

List and inspect extensions:

~~~bash
cheeku-infinity permitdock list
cheeku-infinity permitdock list --json
cheeku-infinity permitdock inspect hello-world
~~~

Record or revoke permission consent:

~~~bash
cheeku-infinity permitdock grant hello-world workspace.read
cheeku-infinity permitdock revoke hello-world workspace.read
~~~

Remove a manifest and its grants:

~~~bash
cheeku-infinity permitdock remove hello-world
~~~

Use an isolated data directory:

~~~bash
cheeku-infinity permitdock --store ./permitdock-data list
~~~

## Data files

- extensions/<id>.json — validated extension manifests.
- approvals.json — explicit permission grants.
- audit.jsonl — registry, grant, revoke, and removal events.

Writes to JSON state files use temporary files and atomic replacement. The audit file intentionally remains after an extension is removed.
Before a registry or permission-state change, PermitDock checks that the complete event fits within the 25 MiB audit-log limit. When it cannot fit, the operation is rejected before changing the manifest or permission ledger. Registry reads and mutations are serialized through a process-local lock and an operating-system file lock, so concurrent cooperating processes do not overwrite each other's permission updates. Manual edits outside PermitDock are not coordinated, and the log is not cryptographically tamper-proof.

## Security and limitations

- No extension code is executed by this MVP.
- No remote URL fetching, automatic updates, or plugin installation is performed.
- Grants are local consent records only. They do not enforce runtime isolation.
- process.execute, network.access, and workspace.write should be treated as high-impact requests.
- Review an extension's source, publisher, dependencies, and requested permissions before granting consent.
- Do not store API keys, passwords, tokens, or other secrets in extension manifests.
- Registry reads and mutations are serialized through a process-local lock and an operating-system file lock, so concurrent cooperating processes do not overwrite permission updates. Manual edits outside PermitDock are not coordinated.

## Tests

Run the complete repository test suite:

~~~bash
python -m pytest -q
~~~

PermitDock-specific tests are in tests/test_permitdock.py.

## Roadmap

- [x] Strict manifest validation.
- [x] Local manifest registry.
- [x] Explicit grant and revoke records.
- [x] Append-only audit events.
- [x] Automated tests and CI smoke check.
- [ ] Runtime permission enforcement and isolated execution (separate, security-reviewed milestone).
- [ ] Signed manifests and verified publisher identities.
- [ ] Extension update and rollback workflow.
