"""Read-only, bounded local secret-pattern scanner."""
import os
import re
from dataclasses import dataclass
from pathlib import Path

RULES = (
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    (
        "credential-assignment",
        re.compile(
            r"""(?ix)
            \b
            (?:[A-Z][A-Z0-9]*[_-])*
            (?:API[_-]?KEY|ACCESS[_-]?KEY|SECRET(?:[_-]?ACCESS[_-]?KEY)?|TOKEN|PASSWORD)
            ["']?\s*[:=]\s*
            (?:
                "(?:[^"\\]|\\.){8,}"
                | '(?:[^'\\]|\\.){8,}'
                | [^\s,;}\]]{8,}
            )
            """
        ),
    ),
)
SKIP = frozenset({".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"})
MAX_FILE_BYTES = 1_000_000
MAX_FILES = 100_000
MAX_FINDINGS = 10_000


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    excerpt: str


def _redact_spans(line: str, spans: list[tuple[int, int]]) -> str:
    """Replace all overlapping secret matches without exposing unmatched values."""
    if not spans:
        return line

    merged: list[list[int]] = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])

    redacted = line
    for start, end in reversed(merged):
        redacted = redacted[:start] + "[REDACTED]" + redacted[end:]
    return redacted


def scan_directory(root, *, max_files=MAX_FILES, max_findings=MAX_FINDINGS):
    """Scan regular UTF-8 files without following links, modifying files, or returning secrets."""
    if not isinstance(max_files, int) or isinstance(max_files, bool) or not 1 <= max_files <= MAX_FILES:
        raise ValueError(f"max_files must be between 1 and {MAX_FILES}.")
    if not isinstance(max_findings, int) or isinstance(max_findings, bool) or not 1 <= max_findings <= MAX_FINDINGS:
        raise ValueError(f"max_findings must be between 1 and {MAX_FINDINGS}.")

    base = Path(root).expanduser().resolve()
    if not base.is_dir():
        raise NotADirectoryError(base)

    findings = []
    scanned = 0
    for current, directories, filenames in os.walk(base, followlinks=False):
        directories[:] = sorted(
            name
            for name in directories
            if name not in SKIP and not (Path(current) / name).is_symlink()
        )
        for filename in sorted(filenames):
            path = Path(current) / filename
            if path.is_symlink() or not path.is_file():
                continue

            scanned += 1
            if scanned > max_files:
                raise ValueError(f"Directory exceeds the {max_files}-file scan limit.")

            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                lines = path.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeError):
                continue

            relative = path.relative_to(base).as_posix()
            for number, line in enumerate(lines, 1):
                matches = [
                    (rule, match.start(), match.end())
                    for rule, pattern in RULES
                    for match in pattern.finditer(line)
                ]
                if not matches:
                    continue

                excerpt = _redact_spans(
                    line, [(start, end) for _, start, end in matches]
                )[:160]
                for rule, _, _ in matches:
                    findings.append(Finding(relative, number, rule, excerpt))
                    if len(findings) >= max_findings:
                        return findings

    return findings
