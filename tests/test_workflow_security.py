"""Regression checks for GitHub Actions supply-chain configuration."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
ACTION_DIRECTIVE = re.compile(r"^\s*(?:-\s*)?uses:")
PINNED_ACTION = re.compile(
    r"^\s*(?:-\s*)?uses:\s*[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*@([0-9a-f]{40})\s+#\s+v[0-9][A-Za-z0-9.-]*\s*$"
)


def test_all_external_github_actions_are_pinned_to_full_shas_with_release_comments():
    action_count = 0
    for workflow in sorted(WORKFLOWS.glob("*.yml")):
        for line_number, line in enumerate(
            workflow.read_text(encoding="utf-8").splitlines(), start=1
        ):
            if not ACTION_DIRECTIVE.match(line):
                continue
            if re.search(r"uses:\s*\./", line):
                continue
            action_count += 1
            assert PINNED_ACTION.match(line), (
                f"{workflow.relative_to(ROOT)}:{line_number} must use a full "
                "40-character action commit SHA and a same-line release tag comment."
            )
    assert action_count >= 20


def test_dependabot_checks_github_actions_weekly():
    config = (ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    assert "package-ecosystem: github-actions" in config
    assert "directory: /" in config
    assert "interval: weekly" in config


def test_release_preflight_runs_after_setup_python():
    for filename in (
        "publish-workspace-release.yml",
        "release-workspace.yml",
    ):
        content = (WORKFLOWS / filename).read_text(encoding="utf-8")
        setup = content.index("uses: actions/setup-python@")
        preflight = content.index("name: Validate release inputs")
        assert setup < preflight, filename
