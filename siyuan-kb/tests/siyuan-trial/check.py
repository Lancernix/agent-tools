"""Isolated acceptance examples. No SiYuan API, credentials, live paths or writes."""
import json
import sqlite3
import unittest
from pathlib import Path

FIXTURE = Path(__file__).with_name("fixtures.json")
OLD = "旧页面兼容测试待验证。"
NEW = "旧页面兼容测试已通过。"
SCOPE = "book = 'personal' AND root IN ('00 Home', '03 Knowledge')"


def seed():
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE blocks(
        book TEXT, root TEXT, doc TEXT, title TEXT, block TEXT,
        body TEXT, links TEXT, rev INTEGER DEFAULT 1,
        PRIMARY KEY (doc, block))""")
    for *row, links in json.loads(FIXTURE.read_text(encoding="utf-8")):
        db.execute("INSERT INTO blocks VALUES(?,?,?,?,?,?,?,1)",
                   [*row, json.dumps(links)])
    db.commit()
    return db


class Trial:
    """Test-only operations. Scope is part of each query, including link lookup."""
    def __init__(self, db):
        self.db = db
        self.returned = []

    def _select(self, condition, values):
        rows = self.db.execute(
            "SELECT doc,block,body,links,rev FROM blocks WHERE "
            + SCOPE + " AND (" + condition + ") ORDER BY doc,block", values
        ).fetchall()
        self.returned.extend(rows)
        return rows

    def read(self, doc):
        return self._select("doc=?", (doc,))

    def search(self, term):
        return self._select("instr(title,?) OR instr(body,?)", (term, term))

    def block(self, doc, block):
        rows = self._select("doc=? AND block=?", (doc, block))
        return rows[0] if rows else None

    def update(self, original, desired, lost_reply=False):
        if not original:
            return "unavailable"
        doc, block, old, _, rev = original
        current = self.block(doc, block)
        if not current:
            return "unavailable"
        if current[2] == desired:
            return "unchanged"
        if current != original:
            return "conflict"
        with self.db:
            result = self.db.execute(
                "UPDATE blocks SET body=?,rev=rev+1 WHERE " + SCOPE
                + " AND doc=? AND block=? AND body=? AND rev=?",
                (desired, doc, block, old, rev))
        if result.rowcount != 1:
            return "conflict"
        try:
            if lost_reply:
                raise TimeoutError("Simulated lost acknowledgement after commit")
        except TimeoutError:
            saved = self.block(doc, block)
            return "recovered" if saved and saved[2] == desired else "unknown"
        saved = self.block(doc, block)
        return "verified" if saved and saved[2] == desired else "unknown"


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = seed()
        self.addCleanup(self.db.close)
        self.a = Trial(self.db)

    def tearDown(self):
        for row in self.a.returned:
            self.assertNotIn("CANARY", row[2])
            self.assertNotIn(row[0], {"inbox", "w-ref", "w-incident"})

    def test_map_and_reason(self):
        entry = self.a.read("map")[0]
        topic = self.a.read(json.loads(entry[3])[0])[0]
        article = self.a.read(json.loads(topic[3])[0])
        body = next(r[2] for r in article if r[1] == "decision")
        self.assertIn("37 小时", body)
        self.assertIn("隔天交班", body)
        self.assertEqual({r[0] for r in self.a.returned}, {"map","policy","release"})

    def test_unlisted_and_namesakes(self):
        self.assertNotIn("incident", self.a.read("policy")[0][3])
        self.assertEqual({r[0] for r in self.a.search("旧标签页")}, {"incident"})
        self.assertIn("R17", self.a.search("旧标签页加载失败")[0][2])

    def test_cross_links_and_direct_ids(self):
        for doc in json.loads(self.a.read("policy")[0][3]):
            rows = self.a.read(doc)
            self.assertEqual(bool(rows), doc == "release")
        self.assertEqual(self.a.read("w-incident"), [])
        self.assertEqual(self.a.search("CANARY"), [])

    def test_forbidden_edit(self):
        n = self.db.total_changes
        for doc in ("w-ref", "inbox"):
            fake = (doc, "note", "bad", "[]", 1)
            self.assertEqual(self.a.update(fake, NEW), "unavailable")
        self.assertEqual(self.db.total_changes, n)

    def test_patch_only_and_new_session(self):
        before = self.a.read("release")
        status = self.a.block("release","status")
        self.assertEqual(status[2], OLD)
        n = self.db.total_changes
        self.assertEqual(self.a.update(status, NEW), "verified")
        b = Trial(self.db)
        after = b.read("release")
        self.assertEqual([r for r in before if r[1] != "status"],
                         [r for r in after if r[1] != "status"])
        self.assertEqual(b.block("release","status")[2], NEW)
        self.assertEqual(b.update(b.block("release","status"), NEW), "unchanged")
        self.assertEqual(self.db.total_changes - n, 1)

    def test_two_editors(self):
        stale = self.a.block("release","status")
        b = Trial(self.db)
        self.assertEqual(b.update(stale, "交班时仍复现，暂停发布。"), "verified")
        self.assertEqual(self.a.update(stale,NEW), "conflict")
        self.assertEqual(self.a.block("release","status")[2], "交班时仍复现，暂停发布。")

    def test_unrelated_edit_preserved(self):
        stale = self.a.block("release","status")
        b = Trial(self.db)
        self.assertEqual(b.update(b.block("release","manual"), "手写备注已改。"), "verified")
        self.assertEqual(self.a.update(stale, NEW), "verified")
        self.assertEqual(self.a.block("release","manual")[2], "手写备注已改。")

    def test_lost_ack(self):
        row = self.a.block("release","status")
        n = self.db.total_changes
        self.assertEqual(self.a.update(row, NEW, lost_reply=True), "recovered")
        self.assertEqual(self.a.update(row,NEW), "unchanged")
        self.assertEqual(self.db.total_changes - n, 1)

    def test_deleted_block(self):
        row = self.a.block("release","status")
        self.db.execute("DELETE FROM blocks WHERE doc='release' AND block='status'")
        self.assertEqual(self.a.update(row,NEW), "unavailable")
        self.assertIsNone(self.a.block("release","status"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
