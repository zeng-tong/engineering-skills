"""独立运行 python3 tests/test_ui_snapshot.py，所有输入均为临时文件。"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "ui-design-handoff/scripts/snapshot.py"


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "原型"
        self.target = self.root / "snapshots/v1"
        self.manifest = self.target / "snapshot.json"
        (self.source / "assets").mkdir(parents=True)
        (self.source / "index.html").write_bytes(b"<h1>Test</h1>")
        (self.source / "assets/test.png").write_bytes(bytes(range(256)))
        (self.source / ".env").write_bytes(b"hidden")
        (self.source / "other").write_bytes(b"not selected")

    def invoke(self, *args, ok=True):
        proc = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              text=True, capture_output=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr + proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)
        return proc.stdout

    def create(self):
        return self.invoke("create", self.source, self.target,
                           "--file", "index.html", "--file", "assets/test.png")

    def test_selected_files_only_and_stable_fingerprint(self):
        message = self.create()
        names = {"index.html", "assets/test.png"}
        self.assertEqual({str(f.relative_to(self.target)) for f in self.target.rglob("*")
                          if f.is_file()}, names | {"snapshot.json"})
        self.assertEqual(json.loads(self.manifest.read_text(encoding="utf-8")), {
            "files": {n: hashlib.sha256((self.source / n).read_bytes()).hexdigest()
                      for n in names}})
        (self.source / "index.html").write_bytes(b"new revision")
        self.assertEqual(self.invoke("verify", self.target), message)
        self.assertIn(hashlib.sha256(self.manifest.read_bytes()).hexdigest(), message)

    def test_no_overwrite(self):
        self.create()
        original = self.manifest.read_bytes()
        self.invoke("create", self.source, self.target, "--file", "other", ok=False)
        self.assertEqual(self.manifest.read_bytes(), original)
        self.invoke("verify", self.target)

    def test_invalid_input(self):
        (self.root / "outside").write_bytes(b"private")
        (self.source / "link").symlink_to(self.source / "index.html")
        (self.source / "dir").symlink_to(self.source / "assets")
        (self.source / "snapshot.json").write_bytes(b"{}")
        for name in ("", "../outside", "assets/../index.html", str(self.source / "other"),
                     "a\\b", ".env", "link", "dir/test.png", "snapshot.json",
                     "missing", "assets", "index.html"):
            with self.subTest(name=name):
                self.invoke("create", self.source, self.target, "--file", "index.html",
                            "--file", name, ok=False)
                self.assertFalse(self.target.exists())
        self.invoke("create", self.source, self.target, ok=False)

    def test_missing_or_changed_files(self):
        self.create()
        image = self.target / "assets/test.png"
        image.write_bytes(b"changed")
        self.invoke("verify", self.target, ok=False)
        image.unlink()
        self.invoke("verify", self.target, ok=False)
        image.symlink_to(self.source / "assets/test.png")
        self.invoke("verify", self.target, ok=False)

    def test_extra_files_and_symlinks(self):
        self.create()
        extra = self.target / "assets/.hidden"
        extra.touch()
        self.invoke("verify", self.target, ok=False)
        extra.unlink()
        extra.symlink_to(self.source)
        self.invoke("verify", self.target, ok=False)
        extra.unlink()
        extra.mkdir()
        self.invoke("verify", self.target, ok=False)

    def test_invalid_manifest(self):
        self.create()
        original = self.manifest.read_text(encoding="utf-8")
        for data in ("{", "[]", "{}", '{"files": {}}', '{"files": {"x": null}}',
                     '{"files": {},' + original[1:], original.replace("index.html", "../outside"),
                     original.replace("index.html", ".hidden")):
            with self.subTest(data=data):
                self.manifest.write_text(data, encoding="utf-8")
                self.invoke("verify", self.target, ok=False)
        self.manifest.unlink()
        self.invoke("verify", self.target, ok=False)
        alternate = self.root / "alternate"
        alternate.write_text(original, encoding="utf-8")
        self.manifest.symlink_to(alternate)
        self.invoke("verify", self.target, ok=False)


if __name__ == "__main__":
    unittest.main()
