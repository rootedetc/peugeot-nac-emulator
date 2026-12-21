"""Offline packaging tests using only synthetic Git data."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile


class PublicReleaseTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.source = b"print('synthetic source')\n"
        (self.root / "sample.py").write_bytes(self.source)
        (self.root / "private.txt").write_text("not in the manifest")
        (self.root / "alias.py").symlink_to("sample.py")
        (self.root / "binary.py").write_bytes(b"\x00")
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "Synthetic fixture")
        self.tool = self.root / "tools/public_release.py"
        self.tool.parent.mkdir()
        shutil.copyfile(Path(__file__).with_name(self.tool.name), self.tool)
        self.archive = self.root / "out.zip"

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True)

    def manifest(self, *entries):
        self.tool.with_name("public_release_allowlist.json").write_text(json.dumps([
            {"path": path, "sha256": hashlib.sha256(data).hexdigest()}
            for path, data in entries
        ]))

    def run_tool(self, action, archive=None):
        return subprocess.run(
            [sys.executable, str(self.tool), action, str(archive or self.archive)],
            capture_output=True,
        ).returncode

    def test_exact_reproducible_archive_and_tamper_rejection(self):
        self.manifest(("sample.py", self.source))
        (self.root / "sample.py").write_text("uncommitted edit")
        self.assertEqual(self.run_tool("build"), 0)
        with zipfile.ZipFile(self.archive) as archive:
            self.assertEqual(archive.namelist(), ["sample.py"])
            self.assertEqual(archive.read("sample.py"), self.source)
        second = self.root / "second.zip"
        self.assertEqual(self.run_tool("build", second), 0)
        self.assertEqual(second.read_bytes(), self.archive.read_bytes())
        self.assertEqual(self.run_tool("verify"), 0)
        self.assertEqual(self.run_tool("build"), 1)
        with self.archive.open("ab") as stream:
            stream.write(b"extra data")
        self.assertEqual(self.run_tool("verify"), 1)

    def test_fail_closed_before_creating_output(self):
        for entries in (
            (),
            (("sample.py", b"stale approval"),),
            (("alias.py", self.source),),
            (("binary.py", b"\x00"),),
            (("missing.py", self.source),),
            (("../sample.py", self.source),),
            (("evidence/sample.py", self.source),),
            (("sample.py", self.source), ("SAMPLE.py", self.source)),
        ):
            with self.subTest(entries=entries):
                self.manifest(*entries)
                self.assertEqual(self.run_tool("build"), 1)
                self.assertFalse(self.archive.exists())


if __name__ == "__main__":
    unittest.main()
