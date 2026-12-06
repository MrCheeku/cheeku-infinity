"""Read-only local secret-pattern scanner."""
import re
from dataclasses import dataclass
from pathlib import Path

RULES = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("credential", re.compile(r"""(?i)\b(?:api[_-]?key|token|password|secret)\b\s*[:=]\s*["']?[A-Za-z0-9_./+=-]{12,}""")),
]
SKIP = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"}

@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    excerpt: str

def scan_directory(root):
    base = Path(root).expanduser().resolve()
    if not base.is_dir():
        raise NotADirectoryError(base)
    found = []
    for path in sorted(base.rglob("*")):
        rel = path.relative_to(base)
        if any(part in SKIP for part in rel.parts) or path.is_symlink() or not path.is_file():
            continue
        try:
            if path.stat().st_size > 1_000_000:
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError):
            continue
        for number, line in enumerate(lines, 1):
            for rule, pattern in RULES:
                match = pattern.search(line)
                if match:
                    found.append(Finding(rel.as_posix(), number, rule, line.replace(match.group(), "[REDACTED]")[:160]))
                    break
    return found
