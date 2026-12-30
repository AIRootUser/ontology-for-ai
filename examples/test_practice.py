"""Exercise the published snippets in a temporary workspace. Set ROBOT_JAR for the DL labs."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent / "docs" / "en" / "book"
JAR = Path(os.environ.get("ROBOT_JAR", "study/robot.jar")).resolve()


def blocks(lesson, language):
    text = next(BOOK.glob(lesson + "-*.md")).read_text(encoding="utf-8")
    return re.findall(r"~~~" + language + r"\n(.*?)\n~~~", text, re.S)


class Practice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.study = self.root / "study"
        self.practice("init")

    def run_case(self, *args, success=True):
        p = subprocess.run(args, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           encoding="utf-8", timeout=90)
        self.assertEqual(p.returncode == 0, success, p.stdout)
        return p.stdout

    def practice(self, *args, success=True):
        return self.run_case(sys.executable, HERE / "practice.py", *args, success=success)

    def save(self, name, value):
        path = self.study / name
        path.write_text(value + "\n", encoding="utf-8")
        return path

    def test_first_graph(self):
        drill = blocks("06", "turtle")[0]
        path = self.save("first.ttl", drill)
        self.assertEqual(self.practice("rdf", path, success=False).count("Missing"), 2)
        ladder = "lib:ladder a lib:Tool ; lib:keptAt lib:eastSite ."
        text = drill + "\n" + ladder
        self.save("first.ttl", text)
        expected = blocks("06", "text")[0]
        self.assertEqual(self.practice("rdf", path).strip(), expected)
        self.assertEqual(path.read_text(encoding="utf-8"), text + "\n")

        self.save("first.ttl", drill + "\n" + ladder.replace("lib:eastSite", '"eastSite"'))
        error = self.practice("rdf", path, success=False)
        self.assertEqual(error.count("Missing"), 1)
        self.assertEqual(error.count("Extra"), 1)
        self.assertIn('#keptAt> "eastSite"', error)
        self.assertIn("#keptAt> <https://example.org/tool-library#eastSite>", error)
        full_iri = "<https://example.org/tool-library#eastSite>"
        self.save("first.ttl", drill + "\n" + ladder.replace("lib:eastSite", full_iri))
        self.assertEqual(self.practice("rdf", path).strip(), expected)

    def test_first_graph_syntax(self):
        text = blocks("06", "turtle")[0] + "\nlib:ladder a lib:Tool ; lib:keptAt lib:eastSite ."
        for source, location, fragment in [
            (text.replace("PowerTool .", "PowerTool"), "line 5, column 1",
             "4 | lib:drill a lib:PowerTool\n5 | lib:PowerTool"),
            (text.replace('"T-101" .', '"东区" 。'), "第 7 行第 30 列", '7 | lib:drill lib:assetCode "东区" 。'),
            (text.removesuffix(" ."), "line 8", "8 | lib:ladder a lib:Tool"),
        ]:
            with self.subTest(fragment=fragment):
                path = self.save("first.ttl", source)
                error = self.practice("rdf", path, success=False)
                self.assertIn("Turtle", error)
                self.assertIn(location, error)
                self.assertIn(fragment, error)
                self.assertNotIn("Missing", error)
                self.assertNotIn("Traceback", error)

    def test_first_graph_last_line(self):
        drill = blocks("06", "turtle")[0]
        expected, broken_line = blocks("06", "text")
        start = "lib:ladder a lib:Tool ; lib:keptAt "
        path = self.study / "first.ttl"
        for line, hint in [
            (broken_line, "closing quote"),
            (start + "lib:eastSite", "final period"),
            (start + "<https://example.org/tool-library#east Site> .", "Space inside IRI"),
        ]:
            for ending in ("", "\n", "\r\n"):
                with self.subTest(line=line, ending=ending):
                    source = (drill + "\n" + line + ending).encode()
                    path.write_bytes(source)
                    error = self.practice("rdf", path, success=False)
                    self.assertIn("STOP", error)
                    self.assertIn(hint, error)
                    self.assertNotIn("Traceback", error)
                    self.assertNotIn("Missing", error)
                    if hint != "Space inside IRI":
                        self.assertIn("8 | lib:ladder", error)
                    self.assertEqual(path.read_bytes(), source)

        path.write_bytes((drill + "\n" + start + "lib:eastSite .").encode())
        self.assertEqual(self.practice("rdf", path).strip(), expected)
        self.assertFalse(path.read_bytes().endswith(b"\n"))

    def test_relative_iri_uses_input_file(self):
        data = self.study / "site.ttl"
        data.write_bytes(b"\xef\xbb\xbf<#ladder> <#keptAt> <#eastSite> .")
        query = self.save("site.rq", "SELECT ?site WHERE { ?tool ?p ?site }")
        self.assertIn(data.as_uri() + "#eastSite", self.practice("query", data, query))

    def test_west_and_optional(self):
        data = self.study / "west/data.ttl"
        self.save("west/data.ttl", data.read_text(encoding="utf-8") + "\n".join(blocks("13", "turtle")))
        request = self.save("back.rq", blocks("13", "sparql")[-1])
        self.practice("init")
        result = self.practice("query", data, request)
        self.assertIn("Thu | —", result)
        self.assertIn("行数 = 2", result)

    def test_weekly_tie(self):
        data = self.study / "loans.ttl"
        self.save("loans.ttl", data.read_text(encoding="utf-8") + blocks("13b", "turtle")[-1])
        result = self.practice("query", data, self.study / "weekly.rq")
        self.assertEqual(result.count("#T101 | 3 |"), 2)
        self.assertIn("#L6 |", result)
        self.assertNotIn("#T103", result)

    def test_repair_handoff(self):
        text = blocks("06", "turtle")[-1]
        resend = text + "\n" + next(line for line in text.splitlines() if line.startswith(":W1 "))
        moved = resend.replace(":W2 :concerns :S1", ":W2 :concerns :S2")
        query = self.save("tickets.rq", blocks("13b", "sparql")[-1])
        for snapshot, item in [(text, "S1"), (resend, "S1"), (moved, "S2")]:
            result = self.practice("query", self.save("tickets.ttl", snapshot), query)
            self.assertIn(f"#{item} | 2 | https://example.org/repairs#W2", result)
            self.assertIn("行数 = 1", result)

    def test_raw_and_expanded(self):
        request = self.save("stored.rq", blocks("11", "sparql")[0])
        args = ("query", self.study / "library.ttl", request)
        self.assertIn("行数 = 0", self.practice(*args))
        self.assertIn("行数 = 3", self.practice(*args, "--rl"))
        self.assertIn("行数 = 0", self.practice(*args))

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_probe(self):
        source = (self.study / "library.ttl").read_text(encoding="utf-8")
        path = self.save("model.ttl", source)
        probe = ("java", "-cp", JAR, HERE / "Probe.java", path)
        for question, answer in [("drill a Tool", "YES"), ("loan17 forTool wrench", "NO"),
                                 ("futureLoan forTool wrench", "UNKNOWN")]:
            self.assertIn(answer, self.run_case(*probe, *question.split()))
        self.save("model.ttl", source + "lib:drill lib:normallyKeptAt lib:westSite .")
        self.assertIn("INCONSISTENT", self.run_case(*probe, "drill", "a", "Tool", success=False))

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_north(self):
        shutil.copyfile(JAR, self.study / "robot.jar")
        model = (self.study / "north.ttl").read_text(encoding="utf-8") + blocks("15", "turtle")[0]
        path = self.save("north.ttl", model)
        for name, query in zip(("north.rq", "types.rq"), blocks("15", "sparql"), strict=True):
            self.save(name, query)
        shape = (self.study / "north-shapes.ttl").read_text(encoding="utf-8")
        shape = shape.replace("/tool-library#", "/ontology-course/library#")
        shape = shape.replace("targetClass lib:Tool", "targetNode lib:saw")
        self.save("north-shapes.ttl", shape)
        self.assertIn("PASS North", self.practice("north"))
        self.assertEqual(path.read_text(encoding="utf-8"), model + "\n")
        self.save("north.ttl", model + "\nlib:amina lib:coversTool lib:saw .")
        self.assertIn("No copied conclusions", self.practice("north", success=False))
        self.save("north.ttl", model)
        self.save("north-shapes.ttl", shape.replace("targetNode lib:saw", "targetNode lib:drill"))
        self.assertIn("MinCount", self.practice("north", success=False))


if __name__ == "__main__":
    unittest.main(verbosity=2)
