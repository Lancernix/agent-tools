from pathlib import Path
import re
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from preview import catalog, preview, NAMES


def inventory(paths):
    return {"notebook":"Personal","documents":[dict(id=str(i),path=p) for i,p in enumerate(paths)]}


class Boot(unittest.TestCase):
    def test_catalog(self):
        paths, parents, edges = catalog()
        self.assertEqual(len(paths),22)
        self.assertEqual(sum(not v for v in parents.values()),7)
        self.assertTrue(all(x["status"]=="PLAN" for x in preview()))

    def test_empty(self):
        self.assertTrue(all(x["status"]=="MISSING" for x in preview(inventory([]))))

    def test_existing(self):
        self.assertTrue(all(x["status"]=="KEEP" for x in preview(inventory(catalog()[0].values()))))

    def test_ambiguous(self):
        r = {x["key"]:x["status"] for x in preview(inventory(["00 Home"]*2))}
        self.assertEqual([r[k] for k in ["home","focus","map"]],["BLOCK"]*3)
        self.assertEqual(r["reading"],"MISSING")

    def test_missing_parent(self):
        self.assertEqual(preview(inventory(["00 Home/Current Focus"]))[0]["status"],"BLOCK")

    def test_wrong_scope(self):
        with self.assertRaises(ValueError):
            preview({"notebook":"Work","documents":[]})

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            preview({"notebook":"Personal","documents":[dict(id="x",path="00 Home")]*2})

    def test_examples(self):
        docs = ROOT / "examples"
        self.assertEqual({p.stem for p in docs.glob("*.md")},NAMES)
        for page in docs.glob("*.md"):
            s=page.read_text(encoding="utf-8")
            self.assertIn("虚构示例",s)
            for target in re.findall(r"\]\(([^)]+)\)",s):
                self.assertTrue((docs/target).is_file())
                self.assertEqual((docs/target).resolve().parent,docs.resolve())


if __name__ == "__main__":
    unittest.main(verbosity=2)
