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
