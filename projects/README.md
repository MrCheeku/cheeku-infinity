# CHEEKU INFINITY — First-Party Workspace

All sixteen entries below are internal projects maintained in this repository. These folders are not external repository shortcuts, mirrors or submodules. AgentDock has a working local-registry MVP; the other fifteen workspaces remain in the specification/scaffold stage.

## Workspaces

| ID | Project | Folder | Purpose |
|---|---|---|---|
| sentinel-audit | Sentinel Audit | 01-claude-bughunter | Authorized security review |
| forgeflow | ForgeFlow | 02-superpowers | Software engineering workflows |
| commandfoundry | CommandFoundry | 03-cli-anything | CLI design and generation |
| tinymind-lab | TinyMind Lab | 04-minimind | Small-model experimentation |
| agentdock | AgentDock | 05-cursor-plugins | Coding-agent extension management |
| websift | WebSift | 06-firecrawl | Web extraction and source tracking |
| edgepilot | EdgePilot | 07-nginx | Reverse-proxy configuration |
| tensorbridge | TensorBridge | 08-openvino | Inference benchmarking |
| graphcraft | GraphCraft | 09-diagram-design | Diagram authoring |
| pulseresearch | PulseResearch | 10-last30days-skill | Research and evidence management |
| interfacesmith | InterfaceSmith | 11-stitch-skills | UI/UX design workflows |
| releaseguard | ReleaseGuard | 12-app-store-compliance | Release readiness |
| opscompass | OpsCompass | 13-opensre | Operations and reliability |
| atlasdesk | AtlasDesk | 14-affine | Notes and linked knowledge |
| fetchnest | FetchNest | 15-ghost-downloader-3 | Download management |
| clipsmith | ClipSmith | 16-autoclip | Media clipping workflows |

## Current implementation status

- **AgentDock:** working manifest registry MVP, explicit permission grants/revocations, audit log, CLI, and automated tests. See [AgentDock documentation](../docs/AGENTDOCK.md).
- **Other 15 workspaces:** specifications/scaffolds; their feature implementations and project-specific tests remain pending.

## Implementation contract

A project may be described as implemented only when it has:
1. Working first-party source code.
2. Tests covering its important behavior.
3. Installation and usage documentation.
4. Clear limitations and security boundaries.
5. A review of any third-party dependency or asset licenses.

Except for the AgentDock MVP noted above, the current folders are individual project specifications. Feature sets will be implemented independently; no workspace claims to reproduce complete commercial or large-scale external products.
