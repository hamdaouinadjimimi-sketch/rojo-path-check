import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check import audit


class MappingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "game" / "default.project.json"
        self.project.parent.mkdir()

    def write(self, value):
        tree = {"Folder": {"$path": value, "$properties": {"Name": "demo"}}}
        self.project.write_text(json.dumps({"tree": tree}), encoding="utf-8")

    def test_paths(self):
        for value, expected in [
            (".", "ok"), ("missing", "missing"), ("../shared", "outside"),
            ("C:/game", "absolute"), ("/tmp", "absolute"), ("", "invalid"),
            (False, "invalid"), ({"optional": "none"}, "optional-missing"),
            ({"optional": "../outside"}, "outside"),
        ]:
            with self.subTest(value=value):
                self.write(value)
                self.assertEqual(audit(self.project)[0]["status"], expected)

    def test_monorepo(self):
        (self.root / "shared").mkdir()
        self.write("../shared")
        self.assertEqual(audit(self.project, self.root)[0]["status"], "ok")

    def test_link_escape(self):
        try:
            (self.project.parent / "link").symlink_to(self.root, target_is_directory=True)
        except OSError as error:
            if sys.platform != "win32":
                self.skipTest(str(error))
            import _winapi
            link = self.project.parent / "link"
            _winapi.CreateJunction(str(self.root), str(link))
            self.addCleanup(link.rmdir)
        self.write("link")
        self.assertEqual(audit(self.project)[0]["status"], "outside")

    def test_cli(self):
        for value, code in [(".", 0), ("absent", 1), (None, 2)]:
            self.write(value)
            if value is None:
                self.project.write_text("{", encoding="utf-8")
            cmd = [sys.executable, str(Path(__file__).with_name("check.py")), str(self.project), "--json"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stderr)
            if code != 2:
                self.assertEqual(json.loads(result.stdout)[0]["node"], "tree/Folder")
            else:
                self.assertNotIn("Traceback", result.stderr)
