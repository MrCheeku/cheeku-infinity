import json
import unittest
from pathlib import Path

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

    def test_json_manifest_matches_python_registry(self):
        root = Path(__file__).resolve().parents[1]
        data = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual([x["id"] for x in data["projects"]],
                         [x["id"] for x in PROJECTS])
        self.assertEqual(data["ownership"], "first-party")


if __name__ == "__main__":
    unittest.main()
