import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "feishu-doc-copy-with-images"
sys.path.insert(0, str(SKILL / "scripts"))
import images

XML = '<title>T</title><p id="a">示例</p><img src="Img1" width="400" height="200" scale="0.5"/>'


class Boundary(unittest.TestCase):
    def test_public_package(self):
        for p in SKILL.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                self.assertNotRegex(p.read_text(encoding="utf-8").lower(),
                                    r"scys\.com|skillhub|run-report|runevents|fetched_source|created_copy|verified_images")
        manifest = json.loads((SKILL / "manifest.json").read_text(encoding="utf-8"))
        plugin = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], "0.1.8")
        self.assertEqual(plugin["version"], manifest["version"])
        self.assertIn("allowed-tools:", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual((SKILL / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_media(self):
        for fragment in [
            '<a href="https://example.invalid/x" type="url-preview">x</a>',
            '<a href="file:///x">x</a>', '<a path="@./x">x</a>',
            '<source token="t"/>', '<whiteboard src="t"/>', '<html5-block/>',
            '<img src="t" width="1" height="2" HREF="https://example.invalid"/>',
            '<img src="t" width="1" height="2" path="@./x"/>',
            '<img src="https://example.invalid" width="1" height="2"/>',
            '<img src="t" width="1" height="2" srcset="other"/>',
            '<img src="t" width="1" height="inf"/>',
            '<img src="t" width="1" height="2" xmlns:x="urn:test" x:href="file:///a"/>',
            '<img src="t" width="1" height="2">x</img>',
            '<p style="background:url(https://example.invalid)">x</p>',
            '<p src="file:///x"/>', '<script/>', '<!DOCTYPE p>',
        ]:
            with self.subTest(fragment=fragment), self.assertRaises(ValueError):
                images.normalize(XML + fragment)

    def test_image(self):
        xml, sizes, body = images.normalize(XML)
        self.assertEqual(sizes, [[200, 100]])
        self.assertNotIn('id=', xml)
        self.assertNotIn('scale=', xml)
        self.assertEqual(images.normalize(xml)[1:], (sizes, body))

    def test_output_confinement(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            src = Path(a) / "input.json"
            src.write_text(json.dumps({"data": {"document": {"content": XML}}}), encoding="utf-8")
            for out in [Path(b) / "copy.xml", Path(a) / "copy.py", Path(a) / "other:copy.xml"]:
                with self.assertRaises(SystemExit):
                    with patch.object(sys, "argv", ["images", "prepare", str(src), str(out)]):
                        images.main()
                self.assertFalse(out.exists())
            if os.name == "posix":
                link = Path(a) / "link.json"
                link.symlink_to(src)
                with self.assertRaises(SystemExit):
                    images.read(link)


class Interactive(unittest.TestCase):
    def setUp(self):
        self.command = self.mock("subprocess.run")
        self.prompt = self.mock("builtins.input")
        self.mock("builtins.print")
        self.mock("sys.stdin.isatty").return_value = True
        self.mock("sys.stdout.isatty").return_value = True
        self.prompt.side_effect = ["READ", "CREATE"]
        self.src = self.reply("src", content=XML)
        self.new = self.reply("copy1", url="https://team.feishu.cn/docx/copy1")
        self.dest = self.reply("copy1", content=XML.replace("Img1", "Img2"))
        self.command.side_effect = [self.src, self.new, self.dest]

    def mock(self, target):
        p = patch(target)
        self.addCleanup(p.stop)
        return p.start()

    def reply(self, doc_id, identity="user", warnings=None, **fields):
        reply = {"identity": identity, "ok": True, "data": {
            "warnings": warnings, "document": {"document_id": doc_id, **fields}}}
        return subprocess.CompletedProcess([], 0, json.dumps(reply).encode())

    def run_copy(self, profile="personal", doc="src"):
        with patch.object(sys, "argv", ["images.py", "copy", profile, doc]):
            images.main()

    def test_confirmed_copy(self):
        self.run_copy()
        self.assertEqual(self.prompt.call_count, 2)
        self.assertEqual(self.command.call_count, 3)
        fetch, create, verify = self.command.call_args_list
        suffix = ["--as", "user", "--profile", "personal"]
        for call, doc in [(fetch, "src"), (verify, "copy1")]:
            self.assertEqual(call.args[0], ["lark-cli", "docs", "+fetch", "--doc", doc,
                                           "--doc-format", "xml", "--detail", "with-ids"] + suffix)
            self.assertIsNone(call.kwargs["input"])
        self.assertEqual(create.args[0], ["lark-cli", "docs", "+create", "--doc-format",
                                         "xml", "--content", "-"] + suffix)
        self.assertEqual(create.kwargs["input"], images.normalize(XML)[0].encode())
        for call in (fetch, create, verify):
            self.assertFalse(call.kwargs.get("shell"))
            self.assertTrue(call.kwargs["check"])
            self.assertGreater(call.kwargs["timeout"], 0)

    def test_no_tty(self):
        sys.stdin.isatty.return_value = False
        with self.assertRaises(SystemExit):
            self.run_copy()
        self.command.assert_not_called()

    def test_reject_inputs_before_read(self):
        for bad in ("--help", "@x", "a b", "x$()", "https://example.invalid", "../foo", "a\n"):
            for args in [(bad, "src"), ("personal", bad)]:
                with self.subTest(args=args), self.assertRaises(SystemExit):
                    self.run_copy(*args)
        self.command.assert_not_called()
        self.prompt.assert_not_called()

    def test_cancel_before_read(self):
        self.prompt.side_effect = ["CREATE"]
        with self.assertRaises(SystemExit):
            self.run_copy()
        self.command.assert_not_called()

    def test_cancel_before_write(self):
        self.prompt.side_effect = ["READ", ""]
        with self.assertRaises(SystemExit):
            self.run_copy()
        self.assertEqual(self.command.call_count, 1)

    def test_source_must_match(self):
        for response in [self.reply("other", content=XML),
                         self.reply("src", identity="bot", content=XML),
                         self.reply("src", content=XML, warnings=["partial"]),
                         self.reply("src", content=XML + '<img href="https://example.invalid"/>'),
                         self.reply("src", content=None)]:
            self.prompt.side_effect = ["READ"]
            self.command.reset_mock()
            self.command.side_effect = [response]
            with self.assertRaises(SystemExit):
                self.run_copy()
            self.assertEqual(self.command.call_count, 1)

    def test_unknown_result_never_retried(self):
        for response in [self.reply("src", url="https://team.feishu.cn/docx/src"),
                         self.reply("copy1", url="https://team.feishu.cn/docx/other"),
                         self.reply("copy1", url="https://team.feishu.cn.example.invalid/docx/copy1"),
                         self.reply("copy1", warnings=["partial"], url="https://team.feishu.cn/docx/copy1"),
                         subprocess.TimeoutExpired("lark-cli", 120),
                         subprocess.CalledProcessError(1, ["lark-cli"], stderr=b"private")]:
            self.prompt.side_effect = ["READ", "CREATE"]
            self.command.reset_mock()
            self.command.side_effect = [self.src, response]
            with self.assertRaises(SystemExit) as error:
                self.run_copy()
            self.assertNotIn("private", str(error.exception))
            self.assertEqual(self.command.call_count, 2)

    def test_readback_mismatch(self):
        self.command.side_effect = [self.src, self.new, self.reply("copy1", content=XML.replace("400", "600"))]
        with self.assertRaisesRegex(SystemExit, "核对失败"):
            self.run_copy()
        self.assertEqual(self.command.call_count, 3)


class LocalFiles(unittest.TestCase):
    def test_private_files(self):
        with tempfile.TemporaryDirectory() as a:
            src = Path(a) / "input.json"
            out = Path(a) / "copy.xml"
            src.write_text(json.dumps({"data": {"document": {"content": XML}}}), encoding="utf-8")
            with patch.object(subprocess, "run") as run:
                with patch.object(sys, "argv", ["images", "prepare", str(src), str(out)]):
                    images.main()
                self.assertEqual(out.read_text(encoding="utf-8"), images.normalize(XML)[0])
                if os.name == "posix":
                    self.assertEqual(out.stat().st_mode & 0o777, 0o600)
                with patch.object(sys, "argv", ["images", "verify", str(src), str(src)]):
                    images.main()
                run.assert_not_called()

    @unittest.skipUnless(os.name == "posix", "POSIX file permissions")
    def test_non_private_or_linked(self):
        with tempfile.TemporaryDirectory() as a:
            src = Path(a) / "input.json"
            src.write_text(json.dumps({"data": {"document": {"content": XML}}}), encoding="utf-8")
            Path(a).chmod(0o755)
            with self.assertRaises(SystemExit):
                images.read(src)
            Path(a).chmod(0o700)
            out = Path(a) / "copy.xml"
            out.symlink_to(Path(a) / "missing")
            with patch.object(sys, "argv", ["images", "prepare", str(src), str(out)]):
                with self.assertRaises(SystemExit):
                    images.main()
            self.assertFalse(out.resolve().exists())
            os.link(src, Path(a) / "alias.json")
            with self.assertRaises(SystemExit):
                images.read(src)


@unittest.skipUnless(os.name == "posix", "Executable CLI stand-in uses POSIX")
class SyntheticCli(unittest.TestCase):
    def test_copy_with_stdin_and_no_live_account(self):
        # PATH contains only the stand-in. No installed CLI can be reached.
        with tempfile.TemporaryDirectory() as directory:
            stub = Path(directory) / "lark-cli"
            stub.write_text(
                f"#!{sys.executable}\n"
                "import json, sys\n"
                "args = sys.argv[1:]\n"
                "assert args[-4:] == ['--as', 'user', '--profile', 'demo']\n"
                "if args[1] == '+create':\n"
                "    assert args[2:6] == ['--doc-format', 'xml', '--content', '-']\n"
                f"    assert sys.stdin.buffer.read() == {images.normalize(XML)[0].encode()!r}\n"
                "    doc = dict(document_id='new1', url='https://example.larksuite.com/docx/new1')\n"
                "else:\n"
                "    assert args[1] == '+fetch' and args[3] in ('source1', 'new1')\n"
                f"    doc = dict(document_id=args[3], content={XML!r})\n"
                "print(json.dumps(dict(ok=True, identity='user', data=dict(document=doc))))\n",
                encoding="utf-8")
            stub.chmod(0o700)
            with patch.dict(os.environ, {"PATH": directory, "HOME": directory}, clear=True), \
                    patch("sys.stdin.isatty", return_value=True), \
                    patch("sys.stdout.isatty", return_value=True), \
                    patch("builtins.input", side_effect=["READ", "CREATE"]), \
                    patch("builtins.print") as output:
                images.copy("demo", "source1")
                output.assert_any_call("正文及图片显示尺寸核对通过", [[200, 100]])
