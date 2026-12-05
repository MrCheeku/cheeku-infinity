import contextlib
import io
import json
import unittest

from cheeku_infinity.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(args)
        return code, out.getvalue(), err.getvalue()

    def test_list_json_has_sixteen_workspaces(self):
        code, output, _ = self.run_cli(["list", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(output)), 16)

    def test_filter_by_kind_and_domain(self):
        code, output, _ = self.run_cli(["list", "--kind", "application"])
        self.assertEqual(code, 0)
        self.assertIn("atlasdesk", output)
        self.assertNotIn("websift", output)
        code, output, _ = self.run_cli(["list", "--domain", "research"])
        self.assertEqual(code, 0)
        self.assertIn("pulseresearch", output)

    def test_info_and_unknown_workspace(self):
        code, output, _ = self.run_cli(["info", "forgeflow"])
        self.assertEqual(code, 0)
        self.assertIn("ForgeFlow", output)
        self.assertNotIn("github.com", output)
        code, _, error = self.run_cli(["info", "missing"])
        self.assertEqual(code, 2)
        self.assertIn("Unknown workspace", error)

    def test_open_prints_internal_documentation(self):
        code, output, _ = self.run_cli(["open", "forgeflow"])
        self.assertEqual(code, 0)
        self.assertIn("ForgeFlow", output)

    def test_doctor_checks_all_workspaces(self):
        code, output, _ = self.run_cli(["doctor"])
        self.assertEqual(code, 0)
        self.assertIn("16 first-party workspace folders", output)


if __name__ == "__main__":
    unittest.main()
