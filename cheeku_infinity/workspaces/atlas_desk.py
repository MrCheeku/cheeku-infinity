"""Bounded local Markdown note vault with safe IDs and atomic creation."""
import json
import os
import re
import tempfile
from pathlib import Path

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
MAX_NOTE_BYTES = 2_000_000
MAX_NOTES = 100_000


class Vault:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        if self.root.is_symlink() or not self.root.is_dir():
            raise ValueError("Vault root must be a regular directory.")

    def _path(self, note_id):
        if not isinstance(note_id, str) or not SLUG.fullmatch(note_id):
            raise ValueError("Invalid note ID.")
        path = self.root / f"{note_id}.md"
        if path.is_symlink():
            raise ValueError("Symbolic link notes are unsupported.")
        return path

    def create(self, note_id, title, content, tags=()):
        path = self._path(note_id)
        if not isinstance(title, str) or not title.strip() or len(title) > 200:
            raise ValueError("Title must be a non-empty string of at most 200 characters.")
        if not isinstance(content, str) or len(content.encode("utf-8")) > MAX_NOTE_BYTES:
            raise ValueError(f"Note content exceeds the {MAX_NOTE_BYTES}-byte limit.")
        if not isinstance(tags, (tuple, list)) or len(tags) > 50:
            raise ValueError("Tags must be a list or tuple of at most 50 items.")
        if any(not isinstance(tag, str) for tag in tags):
            raise ValueError("Every tag must be a string.")
        clean = tuple(sorted({tag.strip().lower() for tag in tags if tag.strip()}))
        if any(not re.fullmatch(r"[a-z0-9-]{1,32}", tag) for tag in clean):
            raise ValueError("Invalid tag.")
        if len(self.list_ids()) >= MAX_NOTES:
            raise ValueError(f"Vault is limited to {MAX_NOTES} notes.")

        metadata = json.dumps({"title": title.strip(), "tags": clean}, ensure_ascii=False)
        body = f"---\n{metadata}\n---\n\n{content}"
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.root, delete=False) as stream:
                temporary = stream.name
                stream.write(body)
            # Hard-link creation is atomic and fails rather than overwriting an existing note.
            try:
                os.link(temporary, path)
            except FileExistsError:
                raise FileExistsError(note_id) from None
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
        return {"id": note_id, "title": title.strip(), "tags": clean}

    def get(self, note_id):
        path = self._path(note_id)
        if not path.is_file():
            raise KeyError(note_id)
        if path.stat().st_size > MAX_NOTE_BYTES + 4096:
            raise ValueError("Note exceeds the configured read limit.")
        return path.read_text(encoding="utf-8")

    def list_ids(self):
        items = []
        for path in self.root.glob("*.md"):
            if path.is_symlink() or not path.is_file():
                continue
            if SLUG.fullmatch(path.stem):
                items.append(path.stem)
            if len(items) > MAX_NOTES:
                raise ValueError(f"Vault exceeds the {MAX_NOTES}-note limit.")
        return sorted(items)

    def search(self, query):
        if not isinstance(query, str) or not query.strip() or len(query) > 500:
            raise ValueError("Search query must be 1-500 characters.")
        needle = query.casefold()
        return [note_id for note_id in self.list_ids() if needle in self.get(note_id).casefold()]

    def delete(self, note_id):
        path = self._path(note_id)
        if not path.is_file():
            raise KeyError(note_id)
        path.unlink()
