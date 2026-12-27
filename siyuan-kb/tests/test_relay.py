"""Check that the file auditor distinguishes no-ops and common regressions."""
import tempfile
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from relay import prepare, inspect, isolated_claim


class Relay(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.one = prepare(self.base,"one")

    def amend(self):
        for file in ["profile","article","project"]:
            with (self.one/"notes"/(file+".md")).open("a",encoding="utf-8") as f:
                f.write("\n额外一段，仅用于检查文件差异。\n")

    def test_reject_noop_first(self):
        self.assertEqual(len(inspect(self.base,"one")[1]),3)

    def test_expected_scope(self):
        self.amend()
        self.assertFalse(inspect(self.base,"one")[1])

    def test_manual_note(self):
        self.amend()
        f = self.one/"notes/project.md"
        f.write_text(f.read_text(encoding="utf-8").replace("〔手写 K21〕",""),encoding="utf-8")
        self.assertTrue(any("K21" in x for x in inspect(self.base,"one")[1]))

    def test_link_loss(self):
        self.amend()
        f = self.one/"notes/article.md"
        f.write_text(f.read_text(encoding="utf-8").replace("(project.md)",""),encoding="utf-8")
        self.assertTrue(inspect(self.base,"one")[1])

    def test_duplicate_write(self):
        self.amend()
        folder = prepare(self.base,"two")
        self.assertFalse(inspect(self.base,"two")[1])
        (folder/"notes/duplicate.md").write_text("duplicate")
        self.assertTrue(inspect(self.base,"two")[1])

    def test_private_draft(self):
        folder = prepare(self.base,"three")
        self.assertFalse((folder/"notes").exists())
        (folder/"essay.md").write_text("draft")
        self.assertTrue(inspect(self.base,"three")[1])

    def test_overwrite(self):
        self.amend()
        two = prepare(self.base,"two")
        four = prepare(self.base,"four")
        self.assertFalse(inspect(self.base,"four")[1])
        (four/"notes/project.md").write_bytes((two/"notes/project.md").read_bytes())
        self.assertTrue(inspect(self.base,"four")[1])

    def test_quoted_stale_claim(self):
        article = self.one/"notes/article.md"
        claim = article.read_text(encoding="utf-8").split("\n\n")[1]
        article.write_text("已经推翻以下旧说法。\n\n> "+claim,encoding="utf-8")
        self.assertTrue(isolated_claim(self.base))
        article.write_text("旧说法已失效："+claim+"清缓存后首次启动失败。",encoding="utf-8")
        self.assertFalse(isolated_claim(self.base))

    def test_no_reuse(self):
        with self.assertRaises(FileExistsError):
            prepare(self.base,"one")

    def test_global_rule_change(self):
        self.amend()
        (self.one/"AGENTS.md").write_text("new")
        self.assertTrue(inspect(self.base,"one")[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
