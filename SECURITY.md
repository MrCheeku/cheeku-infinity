# Security Policy

## Scope

This policy covers the original CHEEKU INFINITY code maintained in this repository, including the Python CLI, first-party workspace modules, AgentDock registry, package tooling, catalogue data, tests, GitHub Actions workflows, and Android source.

The 16 workspaces are independently developed MVPs. They are not security-certified products, and passing automated tests must not be treated as a guarantee that a workspace is safe for every production environment.

## Reporting a vulnerability

Please do not publish exploitable details in a public issue.

Use GitHub's private vulnerability reporting feature for this repository when it is enabled. Otherwise, contact the maintainer through the [Mr.Cheeku GitHub profile](https://github.com/MrCheeku).

Include the affected version or commit, impact, reproduction steps, and a suggested mitigation when available. Do not include real credentials, private URLs, or personal data in a report.

## Security boundaries

- The CLI resolves and opens local first-party workspace files; it does not clone upstream repositories or execute downloaded installation scripts.
- AgentDock validates and stores extension manifest metadata and explicit permission grants. It does not execute or sandbox third-party extension code.
- Android is maintained as source code only. The repository does not build, upload, sign, or publish APK files.
- Network-facing or external-service integrations must remain opt-in and must document required permissions, credentials, and data handling.
- Review dependencies, generated artifacts, and configuration before using any workspace in a sensitive or production environment.

When reporting an issue, include only the minimum information needed to reproduce it safely.
