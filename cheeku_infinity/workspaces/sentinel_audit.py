"""Read-only, bounded local secret-pattern scanner."""
import os
import re
from dataclasses import dataclass
from pathlib import Path

RULES = (
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("credential", re.compile(r"""(?i)\b(?:api[_-]?key|token|password|secret)\b\s*[:=]\s*["']?[A-Za-z0-9_./+=-]{12,}""")),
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


def scan_directory(root, *, max_files=MAX_FILES, max_findings=MAX_FINDINGS):
    """Scan regular UTF-8 files without following links, modifying files, or returning full secrets."""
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
            name for name in directories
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
                for rule, pattern in RULES:
                    match = pattern.search(line)
                    if match:
                        excerpt = line.replace(match.group(0), "[REDACTED]")[:160]
                        findings.append(Finding(relative, number, rule, excerpt))
                        if len(findings) >= max_findings:
                            return findings
                        break
    return findings
