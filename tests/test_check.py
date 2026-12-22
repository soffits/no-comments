import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parent.parent / "check.py"


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def add(self, path, text):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        subprocess.run(["git", "-C", str(self.repo), "add", "-f", path], check=True)

    def check(self):
        env = {**os.environ, "GITHUB_ACTIONS": "true"}
        return subprocess.run([sys.executable, str(CHECK), str(self.repo)], env=env, capture_output=True, text=True)

    def test_names_only_the_commented_files_of_the_checkout(self):
        self.add("app.py", "# explains\nx = 1\n")
        self.add("web/ui.ts", "const a = 1 // one\n")
        self.add(".github/workflows/ci.yml", "# runs\nname: ci\n")
        self.add("clean.sh", "#!/bin/sh\n# shellcheck disable=SC2016\ntrue\n")
        self.add("out/bundle.js", "// built\n")
        self.add("dist/index.js", "// built\n")
        self.add(".gitattributes", "out/** linguist-generated\n")
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        named = {line.split("file=")[1].split(",")[0] for line in result.stdout.splitlines() if "file=" in line}
        self.assertEqual(named, {"app.py", "web/ui.ts", ".github/workflows/ci.yml"})

    def test_passes_a_checkout_without_comments(self):
        self.add("app.py", '"""Module."""\nx = 1\n')
        self.add("notes.md", "<!-- not checked -->\n")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
