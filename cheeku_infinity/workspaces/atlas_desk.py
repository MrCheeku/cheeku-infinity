"""Local Markdown note vault with tags and full-text search."""
import os
import re
import tempfile
from pathlib import Path

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")

class Vault:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve(); self.root.mkdir(parents=True, exist_ok=True)
    def _path(self, note_id):
        if not isinstance(note_id, str) or not SLUG.fullmatch(note_id): raise ValueError("Invalid note ID.")
        path = self.root / f"{note_id}.md"
        if path.is_symlink(): raise ValueError("Symbolic-link notes are unsupported.")
        return path
    def create(self, note_id, title, content, tags=()):
        path = self._path(note_id)
        if not title.strip(): raise ValueError("Title required.")
        clean = tuple(sorted({t.strip().lower() for t in tags if t.strip()}))
        if any(not re.fullmatch(r"[a-z0-9-]{1,32}", t) for t in clean): raise ValueError("Invalid tag.")
        if path.exists(): raise FileExistsError(note_id)
        text = f"<!-- title: {title.strip()} -->\n<!-- tags: {','.join(clean)} -->\n\n{content}"
        temp = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.root, delete=False) as out:
                temp = out.name; out.write(text)
            os.replace(temp, path)
        finally:
            if temp and os.path.exists(temp): os.unlink(temp)
        return {"id": note_id, "title": title.strip(), "tags": clean}
    def get(self, note_id):
        path = self._path(note_id)
        if not path.is_file(): raise KeyError(note_id)
        return path.read_text(encoding="utf-8")
    def list_ids(self): return sorted(p.stem for p in self.root.glob("*.md") if p.is_file())
    def search(self, query):
        if not query.strip(): raise ValueError("Search query required.")
        return [n for n in self.list_ids() if query.casefold() in self.get(n).casefold()]
    def delete(self, note_id):
        path = self._path(note_id)
        if not path.is_file(): raise KeyError(note_id)
        path.unlink()
