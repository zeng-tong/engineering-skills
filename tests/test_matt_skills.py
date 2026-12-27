"""只在临时 Claude 配置目录中模拟安装、升级和技能覆盖。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "engineering-workflow/scripts/check_matt_skills.py"
PLUGIN = "mattpocock-skills"
MARKET = "claude-plugins-official"
KEY = f"{PLUGIN}@{MARKET}"
FLAG = "disable-model-invocation: true"


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())
    return path


def skill(name, field=FLAG):
    return (f"---\r\nname: {name}\r\ndescription: Test\r\n"
            f"metadata:\r\n  {FLAG}\r\n{field}\r\n---\r\n{FLAG}\r\n").encode()


class MattSkillsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.config = self.home / ".claude"
        self.registry = self.config / "plugins/installed_plugins.json"
        write(self.config / "settings.json", {"enabledPlugins": {KEY: True}})
        self.install("1.0.0")

    def install(self, version, names=("to-spec",)):
        self.root = self.config / "plugins/cache" / MARKET / PLUGIN / version
        record = {"scope": "user", "installPath": str(self.root), "version": version}
        write(self.registry, {"version": 2, "plugins": {KEY: [record]}})
        self.manifest = write(self.root / ".claude-plugin/plugin.json", {
            "name": PLUGIN, "version": version,
            "skills": [f"./skills/engineering/{name}" for name in names]})
        self.skills = self.root / "skills/engineering"
        for name in names:
            write(self.skills / name / "SKILL.md", skill(name))
        self.spec = self.skills / "to-spec/SKILL.md"

    def invoke(self, *args, code=0):
        env = dict(os.environ, HOME=str(self.home), CLAUDE_CONFIG_DIR=str(self.config))
        result = subprocess.run([sys.executable, str(CHECK), *args], cwd=self.home, env=env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_upgrade_follows_registry_and_only_fixes_published_headers(self):
        old = self.spec
        self.install("2.0.0", ("to-spec", "to-tickets", "grill-with-docs"))
        write(self.spec, skill("to-spec", FLAG + "  # keep"))
        write(self.skills / "to-tickets/SKILL.md", skill("to-tickets", "disable-model-invocation: false"))
        write(self.skills / "grill-with-docs/SKILL.md", skill("grill-with-docs", ""))
        write(self.root / "skills/in-progress/experiment/SKILL.md", skill("experiment"))
        files = {p: p.read_bytes() for p in self.home.rglob("SKILL.md")}
        self.assertIn(old, files)
        self.invoke(code=1)
        self.assertEqual(files, {p: p.read_bytes() for p in files})
        self.invoke("--fix")
        files[self.spec] = files[self.spec].replace(b"true  # keep", b"false  # keep")
        self.assertEqual(files, {p: p.read_bytes() for p in files})
        self.invoke()
        os.utime(self.spec, (1, 1))
        self.invoke("--fix")
        self.assertEqual(self.spec.stat().st_mtime, 1)

    def test_match_standalone_copy_by_content(self):
        copy = write(self.config / "skills/to-spec/SKILL.md", skill("to-spec"))
        write(self.spec, skill("to-spec", "disable-model-invocation: false"))
        self.invoke("--fix")
        self.assertEqual(copy.read_bytes(), self.spec.read_bytes())
        other = skill("to-spec") + b"Unrelated local instructions."
        write(copy, other)
        self.invoke("--fix")
        self.assertEqual(copy.read_bytes(), other)

    def test_missing_registry_never_falls_back_to_cache(self):
        self.registry.unlink()
        self.invoke("--fix", code=2)
        self.assertEqual(self.spec.read_bytes(), skill("to-spec"))

    def test_manifest_cannot_target_another_install(self):
        outside = write(self.root.parent / "other/to-spec/SKILL.md", skill("to-spec"))
        manifest = json.loads(self.manifest.read_text())
        manifest["skills"] = ["../other/to-spec"]
        write(self.manifest, manifest)
        self.invoke("--fix", code=2)
        self.assertEqual(outside.read_bytes(), skill("to-spec"))

    def test_disabled_or_ambiguous_installation_is_untouched(self):
        settings = self.config / "settings.json"
        write(settings, {"enabledPlugins": {KEY: False}})
        self.invoke("--fix", code=2)
        write(settings, {"enabledPlugins": {KEY: True}})
        registry = json.loads(self.registry.read_text())
        registry["plugins"][KEY] *= 2
        write(self.registry, registry)
        self.invoke("--fix", code=2)
        self.assertEqual(self.spec.read_bytes(), skill("to-spec"))

    def test_reject_symlink_to_unrelated_file(self):
        target = write(self.home / "outside.md", skill("to-spec"))
        self.spec.unlink()
        self.spec.symlink_to(target)
        self.invoke("--fix", code=2)
        self.assertTrue(self.spec.is_symlink())
        self.assertEqual(target.read_bytes(), skill("to-spec"))

    def test_malformed_field_stops_before_writing(self):
        self.install("2.0.0", ("to-spec", "to-tickets"))
        second = self.skills / "to-tickets/SKILL.md"
        for field in (FLAG + "\r\n" + FLAG, 'disable-model-invocation: "true"'):
            with self.subTest(field=field):
                write(second, skill("to-tickets", field))
                self.invoke("--fix", code=2)
                self.assertEqual(self.spec.read_bytes(), skill("to-spec"))
                self.assertEqual(second.read_bytes(), skill("to-tickets", field))

    def test_unclosed_header_is_not_rewritten(self):
        broken = skill("to-spec").replace(b"\r\n---\r\n", b"\r\n")
        write(self.spec, broken)
        self.invoke("--fix", code=2)
        self.assertEqual(self.spec.read_bytes(), broken)


if __name__ == "__main__":
    unittest.main()
