import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import ram


class VaultTests(unittest.TestCase):
    def setUp(self):
        self.notes = {
            "overview": (dict(type="project", project="A", handoff="[[work]]"), ""),
            "work": (dict(type="work", project="A", review="accepted"), ""),
        }

    def test_scope_and_status(self):
        for scope in ["global", "A", "B"]:
            for status in ["candidate", "active", "superseded"]:
                self.notes[scope + status] = dict(type="memory", status=status, scope=scope), ""
        self.assertEqual(ram.context(self.notes, "A"), ["overview", "work", "globalactive", "Aactive"])

    def test_feedback(self):
        for review in ["pending", "explain", "revision", "accepted", "rejected"]:
            for project in ["A", "B"]:
                self.notes[project + review] = dict(type="decision", project=project, review=review), ""
        self.assertEqual(ram.context(self.notes, "A"),
                         ["overview", "work", "Apending", "Aexplain", "Arevision"])

    def test_cross_project_handoff(self):
        self.notes["work"][0]["project"] = "B"
        with self.assertRaises(ValueError):
            ram.context(self.notes, "A")

    def test_example_and_wrong_scope(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "01 记忆库/全局/规则.md"
            path.parent.mkdir(parents=True)
            text = "---\ntype: memory\nstatus: active\nscope: B\nsource: test\nexample: true\n---\n"
            path.write_text(text, encoding="utf8")
            self.assertEqual(ram.load(Path(tmp)), {})
            path.write_text(text.replace("true", "false"), encoding="utf8")
            with self.assertRaises(ValueError):
                ram.load(Path(tmp))

    def test_missing_source_link(self):
        self.notes["knowledge"] = dict(type="knowledge", source="[[missing]]"), ""
        with self.assertRaises(ValueError):
            ram.check(self.notes)
