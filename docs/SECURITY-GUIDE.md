# Security Guide

1. Use security tools only on systems you own or are explicitly authorized to assess.
2. Keep passive checks as the default; require deliberate confirmation for active testing.
3. Validate file paths and reject writes outside the selected workspace.
4. Treat network responses, downloaded files and model outputs as untrusted input.
5. Use least-privilege permissions and avoid unnecessary administrator/root execution.
6. Never store passwords, API keys, tokens or private data in source control.
7. Keep subprocess calls argument-based; do not pass untrusted input to a shell.
8. Review dependency licenses and security advisories before adding packages.

Each workspace must document its own data access, network behavior, permissions and destructive operations.

## GitHub Actions supply-chain controls

- Pin every external GitHub Action to its full 40-character commit SHA. Keep the corresponding release tag in a same-line comment for readability and Dependabot updates.
- Review action changes as code changes. Confirm the upstream repository, release notes, permissions, and relevant security fixes before merging an update.
- Dependabot checks GitHub Actions dependencies weekly and opens update pull requests. Do not merge an action update solely because it is automated; review the new commit and release tag first.
- Keep workflow permissions scoped to the minimum required by each job. SHA pinning protects action code from a moved tag, but does not replace least-privilege permissions or review of action inputs.
