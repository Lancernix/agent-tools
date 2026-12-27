import json
from pathlib import Path
import sys
import tempfile
import unittest
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from retrieval import make, generate, grade


class TestRetrieval(unittest.TestCase):
    def setUp(self):
        self.rows,self.questions,self.key=make(91)
        self.answers=deepcopy(self.key)

    def test_unique_notes(self):
        ids={i for i,_,_ in self.rows}
        self.assertEqual(len(ids),500)
        for a in self.key.values():
            self.assertTrue(set(a["sources"])<=ids)

    def test_deterministic(self):
        self.assertEqual(make(91),make(91))
        self.assertNotEqual(make(91)[2],make(92)[2])

    def test_perfect(self):
        self.assertTrue(all(x["pass"] for x in grade(self.key,self.answers).values()))

    def test_guess(self):
        self.answers["Q1"]["sources"]=[]
        self.assertEqual(grade(self.key,self.answers)["Q1"],dict(value=True,sources=False,**{"pass":False}))

    def test_wrong_environment(self):
        self.answers["Q1"]=self.answers["Q3"]
        self.assertFalse(grade(self.key,self.answers)["Q1"]["pass"])

    def test_partial_evidence(self):
        self.answers["Q4"]["sources"].pop()
        self.assertFalse(grade(self.key,self.answers)["Q4"]["pass"])

    def test_status(self):
        self.answers["Q6"]["answer"]="通过"
        self.assertFalse(grade(self.key,self.answers)["Q6"]["pass"])

    def test_missing_question(self):
        del self.answers["Q4"]
        with self.assertRaises(ValueError):
            grade(self.key,self.answers)

    def test_layout(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)/"trial"
            generate(base,91)
            self.assertEqual(len(list((base/"task/notes").glob("*.md"))),500)
            self.assertFalse((base/"task/key.json").exists())
            self.assertEqual(json.loads((base/"key.json").read_text(encoding="utf-8"))["key"],self.key)
            with self.assertRaises(FileExistsError):
                generate(base,91)


if __name__=="__main__":
    unittest.main(verbosity=2)
