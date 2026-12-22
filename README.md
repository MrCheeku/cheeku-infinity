<div align="center">

<img src="assets/cheeku-infinity-banner.svg" alt="CHEEKU INFINITY — Beyond Tools. Beyond Limits." width="100%" />

<p>
  <a href="https://github.com/MrCheeku/cheeku-infinity"><img src="https://img.shields.io/github/stars/MrCheeku/cheeku-infinity?style=for-the-badge&label=STARS" alt="GitHub stars" /></a>
  <a href="https://github.com/MrCheeku/cheeku-infinity"><img src="https://img.shields.io/github/last-commit/MrCheeku/cheeku-infinity?style=for-the-badge&label=UPDATED" alt="Last commit" /></a>
  <a href="https://github.com/MrCheeku/cheeku-infinity"><img src="https://img.shields.io/github/repo-size/MrCheeku/cheeku-infinity?style=for-the-badge&label=SIZE" alt="Repository size" /></a>
  <a href="https://github.com/MrCheeku/cheeku-infinity/blob/main/LICENSE"><img src="https://img.shields.io/github/license/MrCheeku/cheeku-infinity?style=for-the-badge&label=LICENSE" alt="MIT License" /></a>
  <a href="https://github.com/MrCheeku/cheeku-infinity/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/MrCheeku/cheeku-infinity/ci.yml?branch=main&style=for-the-badge&label=CI" alt="Continuous integration status" /></a>
</p>

<p><strong>Sixteen first-party workspaces • One unified developer ecosystem • Local-first project navigation</strong></p>

<a href="https://github.com/MrCheeku"><img src="https://img.shields.io/badge/ENGINEERED%20BY-Mr.Cheeku-111827?style=for-the-badge&logo=github&logoColor=white" alt="Engineered by Mr.Cheeku — open GitHub profile" /></a>

</div>

---

## ♾️ What is CHEEKU INFINITY?

**CHEEKU INFINITY** is an original software ecosystem that brings sixteen project workspaces together under one repository. Each workspace has its own identity, purpose, internal folder, and development path. The central catalogue and command-line interface help you discover and open those local workspaces without sending you to unrelated external repositories.

The ecosystem spans developer tooling, engineering workflows, AI and machine learning, security, research, infrastructure, design, productivity, and media tooling.

> **First-party principle:** these workspaces are being developed independently for CHEEKU INFINITY. They are not copied or rebranded upstream repositories. A workspace is only considered a finished product when its own implementation, tests, documentation, and release process are ready.

## ✨ Highlights

| Capability | What it does |
|---|---|
| **Unified project catalogue** | Keeps all 16 workspace IDs, names, categories, descriptions, and internal paths in one registry. |
| **Local project navigation** | Resolves a selected workspace to a folder inside this repository. |
| **CLI workspace browser** | Lists, filters, describes, and opens project documentation from the terminal. |
| **AgentDock MVP** | Validates extension manifests, keeps a local registry, and records explicit permission grants without executing extension code. |
| **Path validation** | Checks that workspace paths remain inside the repository root. |
| **Independent project lifecycles** | Gives each workspace its own implementation module, focused tests, documentation, and source-bundle release path. |
| **Cross-version CI** | Runs the Python test suite across supported Python versions. |
| **Source-first Android folder** | Keeps Android source in the repository; APK building and release publishing are disabled. |

---

## ⚙️ Core Experience

```text
Discover a Workspace
        │
        ▼
Browse the First-Party Catalogue
        │
        ▼
Select a Project ID
        │
        ▼
Resolve Its Internal Folder
        │
        ▼
Read Its Documentation / Work on Its Code
```

CHEEKU INFINITY is designed to be a home for the projects themselves—not an external repository launcher.

---

## 🧭 Project Architecture

> 🎨 **Interactive Mermaid architecture:** this diagram shows how the CLI, catalogue, and internal workspaces connect. It is real Mermaid source, not a screenshot.

```mermaid
flowchart TB
    A[♾️ CHEEKU INFINITY] --> B[🖥️ CLI]
    A --> C[📚 First-Party Catalogue]
    B --> C
    C --> D[🛡️ Sentinel Audit]
    C --> E[🧰 ForgeFlow]
    C --> F[⌨️ CommandFoundry]
    C --> G[🧠 TinyMind Lab]
    C --> H[🤖 AgentDock]
    C --> I[🌐 WebSift]
    C --> J[⚙️ EdgePilot]
    C --> K[📊 TensorBridge]
    C --> L[🗺️ GraphCraft]
    C --> M[🔎 PulseResearch]
    C --> N[🎨 InterfaceSmith]
    C --> O[📦 ReleaseGuard]
    C --> P[🚦 OpsCompass]
    C --> Q[🗂️ AtlasDesk]
    C --> R[⬇️ FetchNest]
    C --> S[🎬 ClipSmith]

    classDef root fill:#263c78,stroke:#93c5fd,color:#ffffff,stroke-width:3px;
    classDef interface fill:#075985,stroke:#7dd3fc,color:#ffffff,stroke-width:2px;
    classDef catalogue fill:#6d28d9,stroke:#c4b5fd,color:#ffffff,stroke-width:2px;
    classDef workspace fill:#0f766e,stroke:#5eead4,color:#ffffff,stroke-width:1.5px;

    class A root;
    class B interface;
    class C catalogue;
    class D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S workspace;
    linkStyle default stroke:#94a3b8,stroke-width:2px;
```

### 🔄 How the pieces connect

```text
👨‍💻 Developer
     │
     ▼
🖥️ CHEEKU INFINITY CLI
     │
     ▼
📚 Internal Catalogue
     │
     ▼
🗂️ Validated Workspace Path
     │
     ▼
📖 Project README / Source / Tests
```

The registry is responsible for discovery and safe local path resolution. Each workspace is responsible for its own features and quality checks.

---

## 🧩 The 16 First-Party Workspaces

| # | Workspace | Domain | Current focus |
|---:|---|---|---|
| 01 | [Sentinel Audit](projects/01-claude-bughunter/README.md) | Cybersecurity | Permission-first security review and evidence reporting |
| 02 | [ForgeFlow](projects/02-superpowers/README.md) | Software Engineering | Planning, TDD, debugging, code review, and release workflows |
| 03 | [CommandFoundry](projects/03-cli-anything/README.md) | Developer Tools | Schema-driven command-line tooling |
| 04 | [TinyMind Lab](projects/04-minimind/README.md) | AI & Machine Learning | Small-model experimentation and evaluation |
| 05 | [AgentDock](projects/05-cursor-plugins/README.md) | AI Coding Agents | Working local extension registry and permission-consent ledger |
| 06 | [WebSift](projects/06-websift/README.md) | Research & Web Data | Respectful web extraction and source tracking |
| 07 | [EdgePilot](projects/07-edgepilot/README.md) | Infrastructure | Reverse-proxy configuration tooling |
| 08 | [TensorBridge](projects/08-openvino/README.md) | AI & Machine Learning | Model-inference benchmarking utilities |
| 09 | [GraphCraft](projects/09-diagram-design/README.md) | Design & Documentation | Technical diagram authoring |
| 10 | [PulseResearch](projects/10-last30days-skill/README.md) | Research Intelligence | Time-bounded research and evidence summaries |
| 11 | [InterfaceSmith](projects/11-stitch-skills/README.md) | Design & Documentation | UI/UX design and accessibility workflows |
| 12 | [ReleaseGuard](projects/12-app-store-compliance/README.md) | App Compliance | Application release-readiness checks |
| 13 | [OpsCompass](projects/13-opensre/README.md) | DevOps & Reliability | Incident triage and reliability reporting |
| 14 | [AtlasDesk](projects/14-atlasdesk/README.md) | Productivity | Local-first notes and linked knowledge |
| 15 | [FetchNest](projects/15-ghost-downloader-3/README.md) | Productivity | Download queue and integrity management |
| 16 | [ClipSmith](projects/16-autoclip/README.md) | Media & Video | Video highlight and short-form edit workflows |

All 16 workspaces now have first functional MVPs, isolated tests, and individual usage guides. See each README for its current scope, limitations, and remaining production milestones.

---

## 🧰 Technology Stack

<div align="center">

### Core Language & Tooling
<img src="https://skillicons.dev/icons?i=python,git,github,linux&theme=dark" alt="Python, Git, GitHub, Linux" />

### Quality & Automation
<img src="https://img.shields.io/badge/Pytest-Automated%20Tests-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="Pytest" />
<img src="https://img.shields.io/badge/Setuptools-Python%20Packaging-3776AB?style=flat-square&logo=python&logoColor=white" alt="Setuptools" />
<img src="https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions" />

</div>

The current unified CLI is built with Python 3.10+ and uses the Python standard library for its runtime. Pytest and pytest-cov are used for development checks.

---

## 📊 Implementation Status

The catalogue and CLI foundation are implemented. All 16 workspaces now have functional, dependency-light MVP implementations, focused automated tests, and individual usage guides. These are first working versions, not claims of production readiness.

| Area | Status |
|---|---|
| First-party catalogue with 16 workspace entries | ✅ Implemented |
| Internal workspace path resolution | ✅ Implemented |
| Direct commands for all 16 workspaces, plus list/info/open/doctor | ✅ Implemented |
| Workspace specifications and ownership boundaries | ✅ Added |
| AgentDock manifest registry, permission ledger, audit log, and CLI | ✅ MVP implemented and tested |
| Other 15 first functional workspace implementations | ✅ MVP implemented |
| Project-specific tests | ✅ Added for all 16 workspaces |
| Workspace-specific source-bundle release workflow | ✅ Added |
| Bounded-input and filesystem hardening across workspace APIs | ✅ First pass added; further review ongoing |
| Android companion links to first-party workspace source | ✅ Added |
| Independent workspace wheel and source-distribution builds | ✅ Added for all 16 workspaces |
| Workspace package build/test matrix | ✅ Added in GitHub Actions |
| Independent GitHub Release workflow | ✅ Added |
| Full production deployment, external-service adapters, and runtime monitoring | 🚧 In progress |
| PyPI publishing with Trusted Publisher | ⏳ Awaiting account-side publisher configuration |
| Python wheel and source distribution build | ✅ Automated in GitHub Actions |
| APK build and APK release publishing | ❌ Disabled |

---

## 🚀 Getting Started

### Requirements

- Python 3.10 or later
- Git
- Internet access only for cloning the repository and installing development dependencies

### 1. Clone the repository

**HTTPS**

```bash
git clone https://github.com/MrCheeku/cheeku-infinity.git
cd cheeku-infinity
```

**SSH**

```bash
git clone git@github.com:MrCheeku/cheeku-infinity.git
cd cheeku-infinity
```

### 2. Install CHEEKU INFINITY

```bash
python -m pip install .
```

### 3. Browse and run the workspaces

```bash
cheeku-infinity list
cheeku-infinity info forgeflow
cheeku-infinity open forgeflow
cheeku-infinity doctor
```

The installed wheel includes the 16 internal workspace guides. A clean `pip install .` installation can run `doctor` without access to the repository checkout.

### 4. Set up a development environment

Create the virtual environment:

```bash
python -m venv .venv
```

Activate it.

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install the development dependencies after activation:

```bash
python -m pip install -e ".[dev]"
```

---

## ⌨️ CLI Reference

| Command | Purpose |
|---|---|
| `cheeku-infinity list` | List all first-party workspaces |
| `cheeku-infinity list --kind tool` | Filter by workspace type |
| `cheeku-infinity list --domain research` | Filter by domain |
| `cheeku-infinity list --json` | Print the internal catalogue as JSON |
| `cheeku-infinity info <id>` | Show details for a workspace |
| `cheeku-infinity open <id>` | Print the selected workspace's own README |
| `cheeku-infinity doctor` | Verify all registered workspace folders and documentation |
| `cheeku-infinity sentinel scan <folder> --json` | Scan local files for exposed secrets; redact every match |
| `cheeku-infinity forgeflow create <file> --project <name> --task <title>` | Create a task plan |
| `cheeku-infinity forgeflow progress <file>` | Summarize task progress |
| `cheeku-infinity forgeflow transition <file> <task-id> <state>` | Update a task state |
| `cheeku-infinity commandfoundry validate <spec.json>` | Validate a declarative CLI specification |
| `cheeku-infinity commandfoundry generate <spec.json>` | Generate parser help from a specification |
| `cheeku-infinity commandfoundry parse <spec.json> -- <args>` | Parse arguments with the generated parser |
| `cheeku-infinity tinymind validate <dataset.jsonl>` | Validate a JSONL dataset and report its statistics |
| `cheeku-infinity agentdock validate <manifest>` | Validate an extension manifest |
| `cheeku-infinity agentdock add <manifest>` | Register manifest metadata without running code |
| `cheeku-infinity agentdock list --json` | List registered extensions as JSON |
| `cheeku-infinity agentdock inspect <id>` | Inspect declared and granted permissions |
| `cheeku-infinity agentdock grant <id> <permission>` | Record explicit permission consent |
| `cheeku-infinity agentdock revoke <id> <permission>` | Revoke permission consent |
| `cheeku-infinity agentdock remove <id>` | Remove an extension manifest and grants |
| `cheeku-infinity websift extract <html> --base-url <url>` | Extract title, visible text and links from saved HTML |
| `cheeku-infinity edgepilot generate --server-name <host> --upstream <host:port>` | Generate a validated NGINX reverse-proxy config |
| `cheeku-infinity tensorbridge benchmark --operation sha256` | Benchmark a bounded built-in operation |
| `cheeku-infinity tensorbridge rank <results.json>` | Rank saved benchmark results by median latency |
| `cheeku-infinity graphcraft generate <spec.json>` | Generate a Mermaid flowchart |
| `cheeku-infinity pulseresearch --ledger <file> add --claim <text> --source-url <url>` | Add a claim and its source to a local evidence ledger |
| `cheeku-infinity pulseresearch --ledger <file> list` | List evidence records |
| `cheeku-infinity interfacesmith audit <html>` | Run accessibility heuristics on saved HTML |
| `cheeku-infinity releaseguard check <manifest.json> --root <folder>` | Validate release metadata and a local artifact |
| `cheeku-infinity opscompass report <incident.json>` | Generate a timezone-aware incident report |
| `cheeku-infinity atlasdesk --vault <folder> list` | List local Markdown notes |
| `cheeku-infinity atlasdesk --vault <folder> create <id> <title> --content <text>` | Create a Markdown note |
| `cheeku-infinity atlasdesk --vault <folder> search <text>` | Search note contents |
| `cheeku-infinity fetchnest --queue <folder> enqueue <https-url> <filename>` | Queue a download job for an external transfer client |
| `cheeku-infinity fetchnest --queue <folder> verify-file <job-id> <file>` | Verify and import a transferred file using SHA-256 |
| `cheeku-infinity clipsmith export <spec.json> --format csv` | Export highlight candidates as CSV or JSON |

Examples:

```bash
cheeku-infinity sentinel scan ./project --json
cheeku-infinity tinymind validate dataset.jsonl
cheeku-infinity graphcraft generate diagram.json
cheeku-infinity clipsmith export highlights.json --format csv
cheeku-infinity opscompass report incident.json
```

Workspace commands use the functionality already provided by each module. WebSift extracts from a local HTML file and makes no network requests; FetchNest queues metadata and verifies a file supplied by a separate transfer client. Use `--help` after any command for its complete options.

---

## 🧪 Testing & Quality

Run the test suite from the repository root:

```bash
python -m pytest -q
```

Run tests with coverage:

```bash
python -m pytest -q --cov=cheeku_infinity --cov-report=term-missing
python -m pytest -q tests/workspaces
```

See [workspace test and release guidance](docs/WORKSPACE_RELEASES.md).

Run the CLI health check and inspect the AgentDock registry:

```bash
cheeku-infinity doctor
cheeku-infinity agentdock list
cheeku-infinity agentdock validate projects/05-cursor-plugins/examples/hello-world.json
```

GitHub Actions runs the full test suite against Python 3.10, 3.11, 3.12, and 3.13. Focused workspace tests run in the [Workspace Quality workflow](.github/workflows/workspace-quality.yml); project source bundles use the manual [Release Workspace workflow](.github/workflows/release-workspace.yml).

---

## 📦 Package & Distribution

The repository keeps one unified Python distribution, `cheeku-infinity`, and can also build **16 separate installable workspace distributions**. Each workspace wheel and source archive is generated from its canonical source module; no second source copy is maintained.

Build one workspace package locally:

```bash
python -m pip install build twine
python scripts/build_workspace_package.py --list
python scripts/build_workspace_package.py --workspace sentinel-audit --version 0.1.0 --output-dir dist/sentinel-audit --run-tests
python -m twine check dist/sentinel-audit/*
```

GitHub Actions builds each of the 16 packages in its own matrix job, runs its focused tests, validates the wheel and source archive, and uploads the artifacts. The manual **Publish Workspace GitHub Release** workflow can attach a selected workspace's distributions to a separately tagged GitHub Release.

GitHub Releases are the supported initial distribution channel. PyPI publishing is not enabled: each package must first be created or claimed on PyPI and configured with a Trusted Publisher for this repository. No long-lived PyPI API token is stored in the project.

---

## 🗂️ Project Structure

<details>
<summary>📂 View repository structure</summary>

```text
cheeku-infinity/
│
├── cheeku_infinity/
│   ├── __init__.py
│   ├── agentdock.py
│   ├── workspaces/              # 15 additional isolated MVP modules
│   ├── catalog.py
│   └── cli.py
│
├── projects/
│   ├── 01-claude-bughunter/      # Sentinel Audit
│   ├── 02-superpowers/          # ForgeFlow
│   ├── 03-cli-anything/         # CommandFoundry
│   ├── 04-minimind/             # TinyMind Lab
│   ├── 05-cursor-plugins/       # AgentDock
│   ├── 06-firecrawl/            # WebSift
│   ├── 07-nginx/                # EdgePilot
│   ├── 08-openvino/             # TensorBridge
│   ├── 09-diagram-design/       # GraphCraft
│   ├── 10-last30days-skill/     # PulseResearch
│   ├── 11-stitch-skills/        # InterfaceSmith
│   ├── 12-app-store-compliance/ # ReleaseGuard
│   ├── 13-opensre/              # OpsCompass
│   ├── 14-affine/               # AtlasDesk
│   ├── 15-ghost-downloader-3/   # FetchNest
│   └── 16-autoclip/             # ClipSmith
│
├── docs/
│   ├── AGENTDOCK.md
│   ├── PRODUCTION_RELEASES.md
│   └── WORKSPACE_RELEASES.md
├── packages/
│   └── workspaces.json
├── scripts/
│   └── build_workspace_package.py
├── tests/
│   ├── workspaces/              # Focused tests for the 15 additional MVPs
│   ├── test_agentdock.py
│   ├── test_package_builder.py
│   ├── test_production_hardening.py
│   ├── test_catalog.py
│   └── test_cli.py
├── android/                     # Source only; no APK publishing
├── assets/
├── .github/workflows/
│   ├── ci.yml
│   ├── publish-python.yml
│   ├── build-workspace-packages.yml
│   └── publish-workspace-release.yml
├── catalog.json
├── pyproject.toml
├── LICENSE
└── README.md
```

</details>

---

## 🔐 Development Principles

- Build original implementations inside their respective workspace folders.
- Do not copy third-party source code, branding, icons, datasets, or assets.
- Review dependency licenses and preserve required notices.
- Keep security-sensitive features permission-first and least-privilege.
- Keep every project independently testable and documented.
- Do not describe a workspace as complete until its implementation and tests support that claim.
- Keep the catalogue paths internal to this repository.

---

## 🗺️ Roadmap

- [x] Establish the first-party repository structure.
- [x] Add the unified catalogue for all 16 workspaces.
- [x] Implement local project navigation through the CLI.
- [x] Add automated tests and multi-version CI.
- [x] Disable APK building and release publishing.
- [x] Deliver the first AgentDock local-registry MVP with tests and permission-consent records.
- [x] Add functional MVP implementations and focused tests for the other 15 workspaces.
- [x] Add a manual workspace-specific source-bundle workflow.
- [x] Add bounded-input, path, symlink, and local-storage hardening to workspace APIs.
- [x] Add Android-to-GitHub source navigation for first-party workspace folders.
- [x] Build independent wheel and source distributions for all 16 workspace packages.
- [x] Add automated package build/test matrix and per-workspace GitHub Release workflow.
- [ ] Complete broader production reviews, external platform adapters, monitoring, and rollback plans.
- [ ] Enable PyPI trusted publishing after account-side project and publisher configuration.
- [ ] Expand documentation, examples, and contribution guidelines across all workspaces.

---

## 🌐 Official Links

<div align="center">

<a href="https://techwithcheeku.lovable.app/"><img src="https://img.shields.io/badge/WEBSITE-TECH%20WITH%20CHEEKU-60A5FA?style=for-the-badge&logo=google-chrome&logoColor=white" alt="Visit Tech with Cheeku website" /></a>

<a href="https://discord.gg/c9Ce54dw96"><img src="https://img.shields.io/badge/DISCORD-JOIN%20THE%20COMMUNITY-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Join the Discord community" /></a>

<a href="https://whatsapp.com/channel/0029Vb9OpwgD8SDvISwrnY"><img src="https://img.shields.io/badge/WHATSAPP-FOLLOW%20THE%20CHANNEL-25D366?style=for-the-badge&logo=whatsapp&logoColor=white" alt="Follow the WhatsApp channel" /></a>

</div>

---

## 👨‍💻 Engineered By

<div align="center">

<a href="https://github.com/MrCheeku"><img src="https://avatars.githubusercontent.com/u/235286067?v=4" width="96" height="96" alt="Mr.Cheeku GitHub avatar" /></a>

### **Mr.Cheeku**

**BSSE Student · Software Developer · AI Enthusiast**

<a href="https://github.com/MrCheeku"><img src="https://img.shields.io/badge/VISIT%20DEVELOPER%20PROFILE-↗-111827?style=for-the-badge&logo=github&logoColor=white" alt="Visit Mr.Cheeku's GitHub profile" /></a>

</div>

---

<div align="center">

<a href="https://github.com/MrCheeku/cheeku-infinity/issues">Report an issue</a>
&nbsp;•&nbsp;
<a href="https://github.com/MrCheeku/cheeku-infinity">View source</a>
&nbsp;•&nbsp;
<a href="https://github.com/MrCheeku">Developer profile</a>

<br /><br />

**CHEEKU INFINITY — Beyond Tools. Beyond Limits.**

*Engineered by Mr.Cheeku*

</div>

---
