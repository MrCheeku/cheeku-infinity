# CHEEKU INFINITY

<div align="center">

<img src="assets/cheeku-infinity-banner.svg" alt="CHEEKU INFINITY" width="100%">

**An original software ecosystem by [Mr.Cheeku](https://github.com/MrCheeku)**

*Sixteen first-party workspaces. One unified project.*

[![CI](https://img.shields.io/github/actions/workflow/status/MrCheeku/cheeku-infinity/ci.yml?branch=main&label=CI)](https://github.com/MrCheeku/cheeku-infinity/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-2ea44f.svg)](LICENSE)

**Engineered by Mr.Cheeku**

</div>

---

## What is CHEEKU INFINITY?

CHEEKU INFINITY is a first-party software ecosystem. Its catalogue points only to project folders maintained inside this repository. Selecting a project means opening its own workspace and documentation—not navigating to somebody else's repository.

The 16 workspaces cover security engineering, software-development workflows, CLI tooling, machine learning, coding-agent extensions, web research, infrastructure, inference benchmarking, diagrams, UI/UX, release compliance, SRE, knowledge management, downloads and media workflows.

**Ownership principle:** the code in this repository is authored for CHEEKU INFINITY. We do not mirror or rebrand third-party repositories, and the project catalogue contains no external repository URLs. Ideas are implemented independently; feature parity with large external products is not claimed.

## The 16 first-party workspaces

| Workspace | Focus |
|---|---|
| [Sentinel Audit](projects/01-claude-bughunter/README.md) | Permission-first security review and evidence reports |
| [ForgeFlow](projects/02-superpowers/README.md) | Planning, TDD, debugging, code review and release workflows |
| [CommandFoundry](projects/03-cli-anything/README.md) | Schema-driven command-line tooling |
| [TinyMind Lab](projects/04-minimind/README.md) | Small-model experimentation and evaluation |
| [AgentDock](projects/05-cursor-plugins/README.md) | Local coding-agent extension registry |
| [WebSift](projects/06-firecrawl/README.md) | Respectful web extraction and source tracking |
| [EdgePilot](projects/07-nginx/README.md) | Reverse-proxy configuration tooling |
| [TensorBridge](projects/08-openvino/README.md) | Model-inference benchmarking utilities |
| [GraphCraft](projects/09-diagram-design/README.md) | Technical diagram authoring |
| [PulseResearch](projects/10-last30days-skill/README.md) | Time-bounded research and evidence summaries |
| [InterfaceSmith](projects/11-stitch-skills/README.md) | UI/UX design and accessibility workflows |
| [ReleaseGuard](projects/12-app-store-compliance/README.md) | Application release-readiness checks |
| [OpsCompass](projects/13-opensre/README.md) | Incident triage and reliability reporting |
| [AtlasDesk](projects/14-affine/README.md) | Local-first notes and linked knowledge |
| [FetchNest](projects/15-ghost-downloader-3/README.md) | Download queue and integrity management |
| [ClipSmith](projects/16-autoclip/README.md) | Video highlight and short-form edit workflows |

Each workspace has a stable internal ID, a local path, its own purpose and its own development lifecycle.

## Current implementation status

The first-party registry, local workspace routing and CLI are implemented. The 16 project folders currently contain their individual specifications and development boundaries. A workspace is not considered a finished product until its own functional code, tests and documentation have been delivered.

| Area | Status |
|---|---|
| First-party registry for all 16 workspaces | Implemented |
| Internal project paths (no external repo destinations) | Implemented |
| CLI list, info, open and doctor commands | Implemented |
| Individual project specifications | Present |
| Complete functional implementation of all 16 products | In progress |
| Python wheel and source distribution build | Automated in CI |
| Independent package for each of the 16 workspaces | Pending real installable implementations |

## GitHub Packages

GitHub Packages supports selected ecosystems such as npm, RubyGems, Maven/Gradle, NuGet and container images. It does **not** currently provide a native Python/PyPI registry. Accordingly, this repository does not claim to publish Python packages to GitHub Packages.

The `cheeku-infinity` Python distribution is built as a wheel and source archive by GitHub Actions. Download the validated build from the workflow's artifacts, or install from a source checkout:

```bash
python -m pip install .
```

The 16 workspace folders are not falsely advertised as 16 independently published packages. Each workspace will receive a package when it has a real installable implementation, package metadata, tests and a release pipeline. For supported package types, the relevant registry can then display those separate packages under this repository.

## Quick start

Requirements: Python 3.10 or newer.

```bash
git clone https://github.com/MrCheeku/cheeku-infinity.git
cd cheeku-infinity
python -m pip install .
```

Browse the workspaces:

```bash
cheeku-infinity list
cheeku-infinity info forgeflow
cheeku-infinity open forgeflow
cheeku-infinity doctor
```

For development:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## CLI commands

| Command | Purpose |
|---|---|
| `cheeku-infinity list` | List all first-party workspaces |
| `cheeku-infinity list --kind tool` | Filter by workspace type |
| `cheeku-infinity list --domain research` | Filter by domain |
| `cheeku-infinity list --json` | Print the internal registry |
| `cheeku-infinity info <id>` | Show details for a workspace |
| `cheeku-infinity open <id>` | Print its own README |
| `cheeku-infinity doctor` | Verify all workspace folders exist |

The old external-source clone/update workflow has been removed. CHEEKU INFINITY is no longer a launcher or catalogue of other people's repositories.

## Project structure

```text
cheeku-infinity/
├── cheeku_infinity/
│   ├── catalog.py
│   └── cli.py
├── projects/
│   ├── 01-claude-bughunter/     # Sentinel Audit
│   ├── 02-superpowers/         # ForgeFlow
│   ├── 03-cli-anything/        # CommandFoundry
│   ├── ...                     # Remaining first-party workspaces
│   └── 16-autoclip/            # ClipSmith
├── android/                    # Source-only project; APK publishing disabled
├── .github/workflows/
│   ├── ci.yml
│   └── publish-python.yml
├── tests/
├── catalog.json
└── README.md
```

## Development principles

- Build original implementations inside this repository.
- Do not copy third-party source code, branding, icons, datasets or assets.
- Do not claim feature parity without implementation and tests.
- Keep security-sensitive operations permission-first and least-privilege.
- Keep each workspace independently testable and documented.
- Add dependencies only when needed and review their licenses.

## License

The original code in this repository is distributed under the MIT License unless a file states otherwise. Third-party dependencies, if introduced later, retain their own licenses and notices.

---

<div align="center">

**CHEEKU INFINITY — Beyond Tools. Beyond Limits.**

*Engineered by [Mr.Cheeku](https://github.com/MrCheeku)*

</div>
