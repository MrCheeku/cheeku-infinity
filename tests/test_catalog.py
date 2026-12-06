import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cheeku_infinity import catalog
from cheeku_infinity.catalog import PROJECTS, PROJECT_BY_ID, workspace_path


class CatalogTests(unittest.TestCase):
    def test_sixteen_unique_first_party_workspaces(self):
        self.assertEqual(len(PROJECTS), 16)
        self.assertEqual(len(PROJECT_BY_ID), 16)
        self.assertTrue(all(item["path"].startswith("projects/") for item in PROJECTS))

    def test_catalog_contains_no_external_repository_destinations(self):
        for item in PROJECTS:
            self.assertNotIn("url", item)
            self.assertNotIn("repository", item)
            self.assertNotIn("branch", item)

    def test_workspace_paths_stay_inside_repository(self):
        root = Path(__file__).resolve().parents[1]
        for item in PROJECTS:
            with self.subTest(project=item["id"]):
                path = workspace_path(item["id"])
                self.assertIn(root, path.parents)
                self.assertTrue(path.is_dir())

    def test_unknown_workspace_path_is_rejected(self):
        with self.assertRaises(KeyError):
            workspace_path("not-a-workspace")

    def test_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "repo"
            root.mkdir()
            entry = {"id": "escape", "path": "../outside"}
            with patch.object(catalog, "ROOT", root), patch.dict(catalog.PROJECT_BY_ID, {"escape": entry}):
                with self.assertRaises(ValueError):
                    workspace_path("escape")

    def test_json_manifests_match_python_registry(self):
        root = Path(__file__).resolve().parents[1]
        canonical = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
        android = json.loads(
            (root / "android/app/src/main/assets/catalog.json").read_text(encoding="utf-8")
        )
        self.assertEqual(canonical["ownership"], "first-party")
        self.assertEqual(canonical["projects"], PROJECTS)
        self.assertEqual(android, canonical)


if __name__ == "__main__":
    unittest.main()
