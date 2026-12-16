import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent

class CLI(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run([sys.executable, str(HERE / "matrix_core.py"), *map(str, args)], capture_output=True, text=True)

    def test_validate_sample(self):
        result = self.invoke("validate", HERE / "example.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("meeting-outline", result.stdout)

    def test_init_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            args = ("init", HERE / "example.json", "--output-dir", directory)
            self.assertEqual(self.invoke(*args).returncode, 0)
            skill = Path(directory, "meeting-outline", "SKILL.md")
            actual = skill.read_text(encoding="utf-8")
            self.assertTrue(actual.startswith("---\nname: meeting-outline\ndescription: "))
            self.assertIn("Do not call tools", actual)
            self.assertNotEqual(self.invoke(*args).returncode, 0)
            self.assertEqual(skill.read_text(encoding="utf-8"), actual)

    def test_reject_invalid_fields(self):
        original = json.loads((HERE / "example.json").read_text())
        for changes in ({"name": "../escape"}, {"description": "a\nb"}, {"instructions": ""}, {"extra": "field"}):
            with self.subTest(changes=changes), tempfile.TemporaryDirectory() as directory:
                manifest = Path(directory, "input.json")
                manifest.write_text(json.dumps(original | changes))
                self.assertNotEqual(self.invoke("validate", manifest).returncode, 0)

    def test_duplicate_field_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory, "input.json")
            manifest.write_text('{"name":"sample","name":"other","description":"abc","instructions":"def"}')
            self.assertIn("duplicate field: name", self.invoke("validate", manifest).stderr)

if __name__ == "__main__":
    unittest.main()
