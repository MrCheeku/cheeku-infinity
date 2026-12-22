# CHEEKU INFINITY — First-Party Workspace

All sixteen entries below are internal projects maintained in this repository. These folders are not external repository shortcuts, mirrors or submodules. PermitDock has a working local-registry MVP; the other fifteen workspaces remain in the specification/scaffold stage.

## Workspaces

| ID | Project | Folder | Purpose |
|---|---|---|---|
| sentinel-audit | KeySweep | 01-claude-bughunter | Authorized security review |
| forgeflow | PlanSmith | 02-superpowers | Software engineering workflows |
| commandfoundry | ArgCraft | 03-cli-anything | CLI design and generation |
| tinymind-lab | RowCheck | 04-minimind | Small-model experimentation |
| agentdock | PermitDock | 05-cursor-plugins | Coding-agent extension management |
| websift | PageLens | 06-firecrawl | Web extraction and source tracking |
| edgepilot | ProxyPilot | 07-nginx | Reverse-proxy configuration |
| tensorbridge | TimeBench | 08-openvino | Inference benchmarking |
| graphcraft | NodeWeave | 09-diagram-design | Diagram authoring |
| pulseresearch | CiteLedger | 10-last30days-skill | Research and evidence management |
| interfacesmith | AccessLens | 11-stitch-skills | UI/UX design workflows |
| releaseguard | PreShipCheck | 12-app-store-compliance | Release readiness |
| opscompass | IncidentFlow | 13-opensre | Operations and reliability |
| atlasdesk | NoteHarbor | 14-affine | Notes and linked knowledge |
| fetchnest | HashFetch | 15-ghost-downloader-3 | Download management |
| clipsmith | CueSmith | 16-autoclip | Media clipping workflows |

## Current implementation status

- **PermitDock:** working manifest registry MVP, explicit permission grants/revocations, audit log, CLI, and automated tests. See [PermitDock documentation](../docs/AGENTDOCK.md).
- **Other 15 workspaces:** specifications/scaffolds; their feature implementations and project-specific tests remain pending.

## Implementation contract

A project may be described as implemented only when it has:
1. Working first-party source code.
2. Tests covering its important behavior.
3. Installation and usage documentation.
4. Clear limitations and security boundaries.
5. A review of any third-party dependency or asset licenses.

Except for the PermitDock MVP noted above, the current folders are individual project specifications. Feature sets will be implemented independently; no workspace claims to reproduce complete commercial or large-scale external products.
