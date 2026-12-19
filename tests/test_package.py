import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "feishu-doc-copy-with-images"


class TestPackage(unittest.TestCase):
    def test_frontmatter_name_matches_dir(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m, "SKILL.md must start with frontmatter")
        fm = m.group(1)
        name = re.search(r"^name:\s*(.+)$", fm, re.M).group(1).strip()
        desc = re.search(r"^description:\s*(.+)$", fm, re.M).group(1).strip()
        self.assertEqual(name, SKILL_DIR.name)
        self.assertTrue(desc)

    def test_no_telemetry(self):
        self.assertFalse((SKILL_DIR / "scripts" / "participation.py").exists())
        for f in SKILL_DIR.rglob("*"):
            if f.is_file():
                t = f.read_text(encoding="utf-8", errors="ignore")
                self.assertNotIn("workers.dev", t, f)
                self.assertNotIn("participation", t, f)

    def test_scripts_exist(self):
        self.assertTrue((SKILL_DIR / "scripts" / "images.py").is_file())
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("scripts/images.py", text)

    def test_no_personal_identifiers(self):
        bad = [re.compile(p) for p in (r"/Users/", r"~/Documents", r"\bou_[0-9a-f]{10,}", r"\bcli_a[0-9a-f]+", r"app_secret")]
        for f in SKILL_DIR.rglob("*"):
            if not f.is_file():
                continue
            t = f.read_text(encoding="utf-8", errors="ignore")
            for rx in bad:
                self.assertIsNone(rx.search(t), f"{rx.pattern} in {f}")

    def test_plugin_metadata(self):
        plugin = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["skills"], "./skills/")
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])
        self.assertEqual(market["plugins"][0]["source"]["path"], ".")
        self.assertTrue((ROOT / plugin["interface"]["composerIcon"].lstrip("./")).is_file())

    def test_readmes(self):
        en = (ROOT / "README.md").read_text(encoding="utf-8")
        zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        self.assertIn("Privacy", en)
        self.assertIn("隐私", zh)
        self.assertIn("No telemetry", en)
        self.assertIn("不含遥测", zh)


class TestCli(unittest.TestCase):
    SCRIPT = SKILL_DIR / "scripts" / "images.py"

    def run_cli(self, *args):
        import subprocess, sys
        return subprocess.run([sys.executable, str(self.SCRIPT), *map(str, args)], text=True, capture_output=True, encoding="utf-8", errors="replace")

    def doc(self, path, content):
        path.write_text(json.dumps({"data": {"document": {"content": content}}}), encoding="utf-8")

    def test_missing_source_file_message(self):
        r = self.run_cli("prepare", "nope.json", "out.xml")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("找不到文件", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_existing_output_not_overwritten(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.doc(root / "src.json", "<p>正文</p>")
            (root / "out.xml").write_text("keep", encoding="utf-8")
            r = self.run_cli("prepare", root / "src.json", root / "out.xml")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("输出文件已存在", r.stderr)
            self.assertEqual((root / "out.xml").read_text(encoding="utf-8"), "keep")

    def test_verify_mismatch_message_is_chinese(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.doc(root / "src.json", "<p>甲</p>")
            self.doc(root / "others.json", "<p>乙</p>")
            r = self.run_cli("verify", root / "src.json", root / "others.json")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("核对失败", r.stderr)
            self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
