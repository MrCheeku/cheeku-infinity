# PermitDock — Local Extension Registry

PermitDock is the first working project implementation inside CHEEKU INFINITY. It is a local metadata registry and permission-consent ledger for coding-agent extensions.

## Design boundaries

PermitDock does not currently execute, import, download, or install extension code. The MVP validates and stores manifest metadata only. A permission grant records a user's choice; it does not imply that a future runtime enforces the grant.

## Components

1. **Manifest validator** — checks a strict versioned JSON schema, stable IDs, semantic numeric versions, bounded text fields, and supported permission identifiers.
2. **Local registry** — stores one validated manifest per extension ID.
3. **Consent ledger** — stores grants separately from manifests so that changing a manifest cannot silently grant itself new access.
4. **Audit trail** — records registration, grant, revoke, and removal events in JSON Lines format.
5. **CLI** — exposes validation, registration, inspection, listing, permission grant/revoke, and removal commands.

## Storage

The default location is ~/.cheeku-infinity/permitdock. Set CHEEKU_INFINITY_PERMITDOCK_HOME or pass --store to use another local directory.

- extensions/<id>.json
- approvals.json
- audit.jsonl

The JSON state files are written with temporary files and atomic replacement. The audit trail is append-only at the application level; it is not cryptographically tamper-proof.

Before registration, permission grants, revocations, and removals, PermitDock calculates the complete JSONL audit-record size and checks that it fits within the 25 MiB audit-log limit. If the log is full, too close to the limit, or is not a regular file, the operation is rejected before the manifest or permission ledger is changed. The append step rechecks capacity before writing. Registry reads and mutations are serialized with a process-local lock and an operating-system file lock, preventing cooperating CLI processes from overwriting one another's permission-ledger updates. This does not protect against manual edits made outside PermitDock or make the audit log cryptographically tamper-proof.

## Manifest schema version 1

Required keys: schema_version, id, name, version, description, author, and permissions.

Supported permissions:

| Permission | Requested capability |
|---|---|
| workspace.read | Read project workspace files |
| workspace.write | Modify project workspace files |
| network.access | Make network requests |
| process.execute | Start subprocesses |

The MVP records these permission strings but does not implement the corresponding capabilities.

## Threat model and limitations

Manifests are untrusted input. The validator rejects unknown keys, unsupported schema versions, invalid IDs, duplicate permission strings, unsupported permissions, malformed versions, unreadable files, and inputs larger than 256 KiB.

The registry does not verify publisher identity, sign manifests, scan extension code, or enforce execution-time sandboxing. Users must inspect the extension source and publisher independently. Runtime execution is intentionally excluded until a separate least-privilege and isolation design is reviewed.

## CLI

Run from the repository root:

~~~bash
cheeku-infinity permitdock validate path/to/manifest.json
cheeku-infinity permitdock add path/to/manifest.json
cheeku-infinity permitdock list
cheeku-infinity permitdock inspect <extension-id>
cheeku-infinity permitdock grant <extension-id> workspace.read
cheeku-infinity permitdock revoke <extension-id> workspace.read
cheeku-infinity permitdock remove <extension-id>
~~~

Use cheeku-infinity permitdock --store <directory> to select an alternate registry location.
