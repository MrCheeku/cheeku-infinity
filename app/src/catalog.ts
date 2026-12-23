export type Suite = "classic" | "module";
export type Tool = {
  id: string;
  name: string;
  moduleName: string;
  suite: Suite;
  engine: string;
  category: string;
  description: string;
  pairedId: string;
};

const pairs = [
  ["keysweep","KeySweep","sentinel_audit","SentinelAudit","Security","Read-only local scanning for exposed credentials and secret patterns."],
  ["plansmith","PlanSmith","forgeflow","ForgeFlow","Engineering","Create task plans, track states and summarize progress."],
  ["argcraft","ArgCraft","commandfoundry","CommandFoundry","Developer tools","Generate validated command-line argument parsers from declarative specs."],
  ["rowcheck","RowCheck","tinymind_lab","TinyMindLab","Data & AI","Validate JSONL datasets, detect malformed rows and duplicate text."],
  ["permitdock","PermitDock","agentdock","AgentDock","Security","Manage extension manifests and explicit permission grants without executing code."],
  ["pagelens","PageLens","websift","WebSift","Research","Extract visible text, titles and normalized links from supplied HTML."],
  ["proxypilot","ProxyPilot","edgepilot","EdgePilot","Infrastructure","Generate validated NGINX reverse-proxy configuration."],
  ["timebench","TimeBench","tensorbridge","TensorBridge","Developer tools","Benchmark bounded operations and compare latency statistics."],
  ["nodeweave","NodeWeave","graphcraft","GraphCraft","Design","Generate Mermaid flowcharts from structured nodes and edges."],
  ["citeledger","CiteLedger","pulse_research","PulseResearch","Research","Keep a local evidence ledger of claims and source metadata."],
  ["accesslens","AccessLens","interface_smith","InterfaceSmith","Accessibility","Audit supplied HTML for common accessibility issues."],
  ["preshipcheck","PreShipCheck","release_guard","ReleaseGuard","Release","Validate release metadata and local artifact readiness."],
  ["incidentflow","IncidentFlow","ops_compass","OpsCompass","Operations","Build timezone-aware incident timelines and postmortem reports."],
  ["noteharbor","NoteHarbor","atlas_desk","AtlasDesk","Productivity","Create, search and manage a local Markdown note vault."],
  ["hashfetch","HashFetch","fetch_nest","FetchNest","Files","Track download jobs and verify locally selected files with SHA-256."],
  ["cuesmith","CueSmith","clip_smith","ClipSmith","Media","Manage timestamped highlights and export edit decision lists."]
] as const;

export const tools: Tool[] = pairs.flatMap(([id,name,moduleName,moduleLabel,category,description]) => [
  { id, name, moduleName, suite: "classic" as const, engine: id, category, description, pairedId: moduleName },
  { id: moduleName, name: moduleLabel, moduleName, suite: "module" as const, engine: id, category, description, pairedId: id }
]);

export const categories = ["All", ...new Set(tools.map((tool) => tool.category))];