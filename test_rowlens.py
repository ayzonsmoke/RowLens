import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import rowlens


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.a, self.b, self.out = [Path(temp.name) / name for name in ("a.csv", "b.csv", "out.html")]
        self.a.write_text("id,x\n1,old\n2,gone\n3,same\n", encoding="utf8")
        self.b.write_text("id,x\n3,same\n1,new\n4,here\n", encoding="utf8")

    def run_cli(self, *args):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = rowlens.main([str(self.a), str(self.b), "-k", "id", *args])
        return code, stdout.getvalue()

    def test_changes(self):
        code, output = self.run_cli("--check", "--json")
        self.assertEqual(code, 1)
        data = json.loads(output)
        self.assertEqual(data["summary"], dict(changed=1, unchanged=1, removed=1, added=1))
        changed, removed, added = data["changes"]
        self.assertEqual(changed["fields"]["x"], dict(before="old", after="new"))
        self.assertIsNone(removed["fields"]["x"]["after"])
        self.assertIsNone(added["fields"]["x"]["before"])

    def test_reordering(self):
        self.b.write_text("\ufeffx,id\nsame,3\ngone,2\nold,1\n", encoding="utf8")
        self.assertEqual(self.run_cli("--check")[0], 0)

    def test_composite_key(self):
        self.a.write_text("id;x\n1;A\n1;B")
        self.b.write_text("id;x\n1;B")
        result = rowlens.compare(self.a, self.b, ["id", "x"], ";")
        self.assertEqual(result["changes"][0]["key"], {"id": "1", "x": "A"})

    def test_strings(self):
        self.b.write_text('id,x\n01,"a,b\nc"\n1,', newline='')
        changes = rowlens.compare(self.a, self.b, ["id"])["changes"]
        self.assertEqual(changes[0]["fields"]["x"]["after"], "a,b\nc")
        self.assertEqual(changes[1]["fields"]["x"]["after"], "")

    def test_invalid_inputs(self):
        for body, error in [
            ("id,x\n1,a\n1,b", "duplicate key"), ("id,x\n ,a", "empty key"),
            ("id,id", "duplicate column"), ("id,", "blank column"),
            ("id,x\n1", "expected 2"), ("x,y", "missing key"),
            ("id,y", "columns differ")
        ]:
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, error):
                self.b.write_text(body)
                rowlens.compare(self.a, self.b, ["id"])

    def test_html(self):
        self.b.write_text("id,x\n1,<script>alert(1)</script>")
        self.assertEqual(self.run_cli("--html", str(self.out))[0], 0)
        page = self.out.read_text(encoding="utf8")
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>alert", page)

    def test_report_separates_searchable_values(self):
        self.a.write_text("id,qty\n42,1")
        self.b.write_text("id,qty\n42,23")
        self.assertEqual(self.run_cli("--html", str(self.out))[0], 0)
        page = self.out.read_text(encoding="utf8")
        self.assertIn("<small>id</small> <span>42</span>", page)
        self.assertIn("<th>qty</th><td><span>1</span></td><td><span>23</span></td>", page)

    def test_no_overwrite(self):
        original = self.a.read_bytes()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            self.run_cli("--html", str(self.a))
        self.assertEqual(caught.exception.code, 2)
        self.assertEqual(original, self.a.read_bytes())
