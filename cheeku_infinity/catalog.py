"""First-party CHEEKU INFINITY workspace registry.

Every entry resolves to code and documentation maintained in this repository.
The registry intentionally contains no links to external project repositories.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROJECTS = [
    {"id":"sentinel-audit","name":"Sentinel Audit","path":"projects/01-claude-bughunter","kind":"tool","domain":"Cybersecurity","description":"Permission-first security review, scope validation, passive checks and evidence reporting.","status":"workspace"},
    {"id":"forgeflow","name":"ForgeFlow","path":"projects/02-superpowers","kind":"skill","domain":"Software Engineering","description":"Original engineering workflows for planning, TDD, debugging, reviews and releases.","status":"workspace"},
    {"id":"commandfoundry","name":"CommandFoundry","path":"projects/03-cli-anything","kind":"tool","domain":"Developer Tools","description":"A schema-driven toolkit for building consistent command-line interfaces.","status":"workspace"},
    {"id":"tinymind-lab","name":"TinyMind Lab","path":"projects/04-minimind","kind":"tool","domain":"AI & Machine Learning","description":"Educational small-model experiments, dataset validation and evaluation utilities.","status":"workspace"},
    {"id":"agentdock","name":"AgentDock","path":"projects/05-cursor-plugins","kind":"tool","domain":"AI Coding Agents","description":"A local registry for coding-agent extensions with explicit permissions.","status":"workspace"},
    {"id":"websift","name":"WebSift","path":"projects/06-firecrawl","kind":"tool","domain":"Research & Web Data","description":"Respectful web extraction with allowlists, structured output and source tracking.","status":"workspace"},
    {"id":"edgepilot","name":"EdgePilot","path":"projects/07-nginx","kind":"tool","domain":"Infrastructure & Networking","description":"Reverse-proxy configuration generation and validation utilities.","status":"workspace"},
    {"id":"tensorbridge","name":"TensorBridge","path":"projects/08-openvino","kind":"tool","domain":"AI & Machine Learning","description":"Reproducible model-inference benchmarking and runtime comparison helpers.","status":"workspace"},
    {"id":"graphcraft","name":"GraphCraft","path":"projects/09-diagram-design","kind":"tool","domain":"Design & Documentation","description":"Structured technical diagram authoring and exportable diagram sources.","status":"workspace"},
    {"id":"pulseresearch","name":"PulseResearch","path":"projects/10-last30days-skill","kind":"skill","domain":"Research & Web Intelligence","description":"Time-bounded research records, source-quality checks and evidence summaries.","status":"workspace"},
    {"id":"interfacesmith","name":"InterfaceSmith","path":"projects/11-stitch-skills","kind":"skill","domain":"Design & Documentation","description":"UI/UX briefs, accessibility reviews and component handoff workflows.","status":"workspace"},
    {"id":"releaseguard","name":"ReleaseGuard","path":"projects/12-app-store-compliance","kind":"tool","domain":"App Security & Compliance","description":"App release-readiness checks and evidence tracking.","status":"workspace"},
    {"id":"opscompass","name":"OpsCompass","path":"projects/13-opensre","kind":"tool","domain":"DevOps & Reliability","description":"Incident triage, runbook organization and reliability reporting.","status":"workspace"},
    {"id":"atlasdesk","name":"AtlasDesk","path":"projects/14-affine","kind":"application","domain":"Productivity","description":"A local-first notes and linked-knowledge workspace.","status":"workspace"},
    {"id":"fetchnest","name":"FetchNest","path":"projects/15-ghost-downloader-3","kind":"application","domain":"Productivity","description":"A desktop download queue with safe destinations and integrity checks.","status":"workspace"},
    {"id":"clipsmith","name":"ClipSmith","path":"projects/16-autoclip","kind":"application","domain":"Media & Video","description":"A media workflow for highlight candidates and short-form edit decision lists.","status":"workspace"},
]
PROJECT_BY_ID = {item["id"]: item for item in PROJECTS}

if len(PROJECT_BY_ID) != len(PROJECTS):
    raise RuntimeError("Workspace IDs must be unique.")

def workspace_path(project_id: str) -> Path:
    """Return a validated in-repository workspace path."""
    item = PROJECT_BY_ID.get(project_id)
    if item is None:
        raise KeyError(project_id)
    target = (ROOT / item["path"]).resolve()
    if ROOT not in target.parents:
        raise ValueError("Workspace path escapes repository root.")
    return target
