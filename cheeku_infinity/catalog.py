"""First-party CHEEKU INFINITY workspace registry.

Every entry resolves to code and documentation maintained in this repository.
The registry intentionally contains no links to external project repositories.
"""
from pathlib import Path

_PACKAGE_ROOT = Path(__file__).resolve().parent
# In a wheel, the workspace documentation is installed inside this package.
# In a source checkout, the canonical project folders remain at repository root.
ROOT = _PACKAGE_ROOT if (_PACKAGE_ROOT / "projects").is_dir() else _PACKAGE_ROOT.parent

PROJECTS = [
    {"id":"sentinel-audit","name":"Sentinel Audit","path":"projects/01-claude-bughunter","kind":"tool","domain":"Cybersecurity","description":"Read-only local source scanner for common credential assignments, AWS access-key patterns, and private-key markers.","status":"mvp"},
    {"id":"forgeflow","name":"ForgeFlow","path":"projects/02-superpowers","kind":"skill","domain":"Software Engineering","description":"Engineering task plans with validated task states, progress summaries, and JSON persistence.","status":"mvp"},
    {"id":"commandfoundry","name":"CommandFoundry","path":"projects/03-cli-anything","kind":"tool","domain":"Developer Tools","description":"Generate Python argparse parsers from a validated declarative argument specification.","status":"mvp"},
    {"id":"tinymind-lab","name":"TinyMind Lab","path":"projects/04-minimind","kind":"tool","domain":"AI & Machine Learning","description":"Validate JSONL training datasets, detect malformed rows and normalized duplicate text, and measure character lengths.","status":"mvp"},
    {"id":"agentdock","name":"AgentDock","path":"projects/05-cursor-plugins","kind":"tool","domain":"AI Coding Agents","description":"A working local registry for coding-agent manifests and explicit permission grants.","status":"mvp"},
    {"id":"websift","name":"WebSift","path":"projects/06-websift","kind":"tool","domain":"Research & Web Data","description":"Extract page title, visible text, and normalized HTTP(S) links from supplied HTML.","status":"mvp"},
    {"id":"edgepilot","name":"EdgePilot","path":"projects/07-edgepilot","kind":"tool","domain":"Infrastructure & Networking","description":"Generate a basic NGINX reverse-proxy configuration after validating hostnames, ports, and size limits.","status":"mvp"},
    {"id":"tensorbridge","name":"TensorBridge","path":"projects/08-openvino","kind":"tool","domain":"AI & Machine Learning","description":"Measure callable latency with warm-up iterations, repeated samples, aggregate statistics, and median-based ranking.","status":"mvp"},
    {"id":"graphcraft","name":"GraphCraft","path":"projects/09-diagram-design","kind":"tool","domain":"Design & Documentation","description":"Generate Mermaid flowchart source from validated nodes and edges.","status":"mvp"},
    {"id":"pulseresearch","name":"PulseResearch","path":"projects/10-last30days-skill","kind":"skill","domain":"Research & Web Intelligence","description":"Store claims alongside source URLs, publication dates, retrieval dates, and titles in a local evidence ledger.","status":"mvp"},
    {"id":"interfacesmith","name":"InterfaceSmith","path":"projects/11-stitch-skills","kind":"skill","domain":"Design & Documentation","description":"Check supplied HTML for common accessibility issues involving image alt text, form labels, duplicate IDs, links, and heading order.","status":"mvp"},
    {"id":"releaseguard","name":"ReleaseGuard","path":"projects/12-app-store-compliance","kind":"tool","domain":"App Security & Compliance","description":"Preflight app metadata, semantic version, platform, HTTPS privacy/support URLs, changelog, and local artifact path.","status":"mvp"},
    {"id":"opscompass","name":"OpsCompass","path":"projects/13-opensre","kind":"tool","domain":"DevOps & Reliability","description":"Create timezone-aware incident timelines and export structured data or Markdown post-incident reports.","status":"mvp"},
    {"id":"atlasdesk","name":"AtlasDesk","path":"projects/14-atlasdesk","kind":"application","domain":"Productivity","description":"Create and search local Markdown notes using safe IDs, tags, list, read, and delete operations.","status":"mvp"},
    {"id":"fetchnest","name":"FetchNest","path":"projects/15-ghost-downloader-3","kind":"application","domain":"Productivity","description":"Track HTTPS download jobs and verify caller-transferred local files with SHA-256 before importing them into a managed folder.","status":"mvp"},
    {"id":"clipsmith","name":"ClipSmith","path":"projects/16-autoclip","kind":"application","domain":"Media & Video","description":"Manage timestamped video highlight candidates and export edit-decision lists as JSON and CSV.","status":"mvp"},
]
PROJECT_BY_ID = {item["id"]: item for item in PROJECTS}


def workspace_path(project_id: str) -> Path:
    """Return a validated workspace path without following symbolic links."""
    item = PROJECT_BY_ID.get(project_id)
    if item is None:
        raise KeyError(project_id)

    relative = Path(item["path"])
    if relative.is_absolute() or not relative.parts or any(
        part in {"", ".", ".."} for part in relative.parts
    ):
        raise ValueError("Workspace path must be a canonical repository-relative path.")

    candidate = ROOT
    for part in relative.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError("Workspace paths cannot contain symbolic links.")

    target = candidate.resolve()
    if target != ROOT and ROOT not in target.parents:
        raise ValueError("Workspace path escapes repository root.")
    return target
