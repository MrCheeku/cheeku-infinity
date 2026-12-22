# CHEEKU INFINITY — First-Party Workspaces

All sixteen entries are first-party projects maintained in this repository. Each workspace has its own purpose, implementation module, focused tests, documentation, and development path. Folder names and CLI commands use CHEEKU INFINITY's own workspace identities.

## Workspaces

| ID | Workspace | Folder | Purpose |
|---|---|---|---|
| keysweep | KeySweep | 01-keysweep | Cybersecurity and secret scanning |
| plansmith | PlanSmith | 02-plansmith | Software engineering task management |
| argcraft | ArgCraft | 03-argcraft | CLI argument and command generation |
| rowcheck | RowCheck | 04-rowcheck | AI training dataset validation |
| permitdock | PermitDock | 05-permitdock | AI agent extension metadata and permission management |
| pagelens | PageLens | 06-pagelens | HTML content extraction |
| proxypilot | ProxyPilot | 07-proxypilot | NGINX reverse-proxy configuration generation |
| timebench | TimeBench | 08-timebench | Performance benchmarking |
| nodeweave | NodeWeave | 09-nodeweave | Diagram and flowchart generation |
| citeledger | CiteLedger | 10-citeledger | Research and evidence management |
| accesslens | AccessLens | 11-accesslens | Website accessibility checking |
| preshipcheck | PreShipCheck | 12-preshipcheck | Application release validation |
| incidentflow | IncidentFlow | 13-incidentflow | Incident management and postmortems |
| noteharbor | NoteHarbor | 14-noteharbor | Local Markdown notes management |
| hashfetch | HashFetch | 15-hashfetch | Download tracking and file verification |
| cuesmith | CueSmith | 16-cuesmith | Video highlight and edit-decision-list management |

## Implementation status

All sixteen workspaces have a first functional implementation in `cheeku_infinity/`, focused tests, and usage documentation. These are early, dependency-light MVPs—not claims of production readiness. PermitDock additionally provides a local manifest registry, explicit permission-consent records, audit logging, and concurrency protection.

## Project boundaries

- Each workspace is independently testable and has its own focused test module.
- The CLI exposes the public workspace names as direct commands.
- Internal Python module names remain implementation details and may retain their historical filenames.
- Network-facing functionality is deliberately bounded: PageLens parses caller-provided HTML, and HashFetch verifies files supplied by an external transfer client.
- No workspace executes untrusted third-party extension code.
