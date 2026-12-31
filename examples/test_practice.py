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

    def test_return_documents(self):
        source, = blocks("05", "turtle")
        query, = blocks("05", "sparql")
        request = self.save("returns.rq", query)

        def check(data, expected):
            result = self.practice("query", self.save("returns.ttl", data), request)
            lines = result.replace("https://example.org/returns#", "").splitlines()
            self.assertEqual(lines, ["sku | count | last", *expected, f"rows / 行数 = {len(expected)}"])

        check(source, ["B | 2 | R1"])
        monday = "2026-06-01T09:00:00Z"
        for old, new, expected in [
            (":R2_10 a :ReturnLine ; :sku :B", ":R2_10 a :ReturnLine ; :sku :A", ["A | 2 | R1"]),
            (":sku :C ; :qty 2", ":sku :C ; :qty 20", ["B | 2 | R1"]),
            (monday, "2026-06-08T00:00:00Z", []),
            (monday, "2026-06-04T14:00:00Z", ["B | 2 | R1", "B | 2 | R2"]),
            ("2026-06-05T11:00:00Z", "2026-06-04T14:00:00Z", ["B | 2 | R1"]),
        ]:
            with self.subTest(original=old, change=new):
                self.assertEqual(source.count(old), 1)
                check(source.replace(old, new), expected)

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

    def test_sticker_lookup(self):
        data = self.study / "west" / "data.ttl"
        original = data.read_text(encoding="utf-8")
        for code in ("T-101", "T-901", "T-102"):
            with self.subTest(code=code):
                data.write_text(original.replace('"T-101"', f'"{code}"'), encoding="utf-8")
                result = self.run_case(sys.executable, data.parent / "run.py")
                self.assertIn("SPARQL after inference: 2 rows", result)
                rows = [line.strip() for line in result.splitlines()]
                self.assertIn(f"lib:drill {code}", rows)
                self.assertIn("lib:ladder T-102", rows)
                self.assertIn("SHACL base data conforms: True", result)

    def test_codes_per_tool(self):
        west = self.study / "west"
        original = (west / "data.ttl").read_text(encoding="utf-8")
        extra, storage = blocks("13", "turtle")[0].splitlines()
        corrected = extra.replace("lib:drill", "lib:polisher")
        request = self.save("code-counts.rq", blocks("13", "sparql")[2])
        reverse = "lib:eastSite lib:stores lib:polisher ."
        for label, additions, expected, owner in [
            ("extra code", [extra], [2, 1], "drill"),
            ("missing and extra", [extra, storage], [2, 1, 0], "drill"),
            ("corrected", [corrected, storage], [1, 1, 1], "polisher"),
            ("reverse only", [extra, reverse], [2, 1, 0], "drill"),
            ("both directions", [corrected, storage, reverse], [1, 1, 1], "polisher"),
        ]:
            with self.subTest(label=label):
                data = self.save("west/data.ttl", original + "\n".join(additions))
                result = self.practice("query", data, request)
                names = ("drill", "ladder", "polisher")
                self.assertEqual(result.splitlines()[1:-1], [
                    f"https://example.org/tool-library#{name} | {count}"
                    for name, count in zip(names, expected)
                ])
                output = self.run_case(sys.executable, west / "run.py")
                rows, report = output.split("SHACL base data conforms: ")
                base = report.split("SHACL base +")[0]
                self.assertIn("after inference: 3 rows", rows)
                self.assertIn(f"lib:{owner} T-104", rows)
                self.assertTrue(base.startswith(str(all(n == 1 for n in expected))))
                self.assertEqual("lib:drill violates sh:MaxCountConstraintComponent" in base, 2 in expected)
                self.assertEqual("lib:polisher missing required value" in base, 0 in expected)

    def test_west_and_optional(self):
        data = self.study / "west/data.ttl"
        _, wrench, loans = blocks("13", "turtle")
        self.save("west/data.ttl", data.read_text(encoding="utf-8") + wrench + "\n" + loans)
        request = self.save("back.rq", blocks("13", "sparql")[-1])
        self.practice("init")
        result = self.practice("query", data, request)
        self.assertIn("Thu | —", result)
        self.assertIn("行数 = 2", result)

    def test_storage_targets(self):
        west = self.study / "west"
        data = (west / "data.ttl").read_text(encoding="utf-8")
        shape = (west / "shapes.ttl").read_text(encoding="utf-8")
        forward, reverse, code = blocks("12", "turtle")
        audit = self.save("east-audit.rq", blocks("12", "sparql")[0])
        typed = "lib:polisher a lib:PowerTool ."
        for case, facts, omitted, violation, audit_code in [
            ("forward", [forward], None, True, "—"),
            ("reverse", [reverse], None, True, "—"),
            ("class only", [typed], None, True, None),
            ("overlap", [typed, forward, reverse], None, True, "—"),
            ("missed subject", [forward], "sh:targetSubjectsOf", False, "—"),
            ("missed object", [reverse], "sh:targetObjectsOf", False, "—"),
            ("repaired", [reverse, code], None, False, "T-104"),
        ]:
            with self.subTest(case=case):
                source = self.save("west/data.ttl", data + "\n".join(facts))
                targets = [line for line in shape.splitlines() if not omitted or omitted not in line]
                self.save("west/shapes.ttl", "\n".join(targets))
                output = self.run_case(sys.executable, west / "run.py")
                rows, report = output.split("SHACL base data conforms: ")
                base, negative = report.split("SHACL base +")
                self.assertIn("after inference: 3 rows" if code in facts else "after inference: 2 rows", rows)
                self.assertEqual("lib:polisher T-104" in rows, code in facts)
                self.assertTrue(base.startswith(str(not violation)))
                self.assertEqual(base.count("lib:polisher missing required value at lib:assetCode"), int(violation))
                self.assertNotIn("lib:eastSite", base)
                self.assertIn("lib:sander missing required value", negative)
                records = self.practice("query", source, audit).splitlines()[1:-1]
                found = [row.split(" | ")[1] for row in records if "#polisher | " in row]
                self.assertEqual(found, [] if audit_code is None else [audit_code])

    def test_blank_codes(self):
        rule, = blocks("04", "turtle")
        west = self.study / "west"
        data = (west / "data.ttl").read_text(encoding="utf-8")
        shapes = (west / "shapes.ttl").read_text(encoding="utf-8")
        missing = data.replace(' ;\n    lib:assetCode "T-101" .', ' .')
        for strict in (False, True):
            if strict:
                self.save("west/shapes.ttl", shapes.replace("sh:datatype", rule + "\n        sh:datatype"))
            for code, display in [(None, None), ("", "[blank, length=0]"), ("   ", "[blank, length=3]"),
                                  ("T-102", "T-102"), ("T-101", "T-101")]:
                with self.subTest(strict=strict, code=code):
                    self.save("west/data.ttl", missing if code is None else data.replace("T-101", code))
                    result = self.run_case(sys.executable, west / "run.py")
                    rows, report = result.split("SHACL base data conforms: ")
                    base = report.split("SHACL base +")[0]
                    self.assertIn("lib:ladder T-102", rows)
                    if code is None:
                        self.assertIn("after inference: 1 row\n", rows)
                        self.assertNotIn("lib:drill", rows)
                        self.assertIn("False\n  lib:drill missing required value at lib:assetCode", base)
                        continue
                    self.assertIn("after inference: 2 rows", rows)
                    self.assertIn(f"lib:drill {display}\n", rows)
                    if strict and code in ("", "   "):
                        self.assertIn("False\n  lib:drill violates sh:PatternConstraintComponent", base)
                    else:
                        self.assertEqual(base.strip(), "True")

    def test_weekly_tie(self):
        data = self.study / "loans.ttl"
        self.save("loans.ttl", data.read_text(encoding="utf-8") + blocks("13b", "turtle")[-1])
        result = self.practice("query", data, self.study / "weekly.rq")
        self.assertEqual(result.count("#T101 | 3 |"), 2)
        self.assertIn("#L6 |", result)
        self.assertNotIn("#T103", result)

    def test_catalog_label_collision(self):
        catalog = (self.study / "catalog.ttl").read_text(encoding="utf-8")
        original = catalog + "\n" + blocks("06b", "turtle")[-1]
        renamed = original.replace('"钻拧工具"@zh', '"电钻"@zh')
        names, passed, types = blocks("06b", "sparql")
        search = self.save("names.rq", names)
        evidence = self.save("passed.rq", passed)
        base = "https://example.org/workshop#"

        def rows(source, request):
            result = self.practice("query", self.save("search.ttl", source), request)
            return result.replace(base, "").splitlines()[1:-1]

        library = ["T101 | drills | true", "T103 | drills | —"]
        self.assertEqual(rows(original, search), library)
        self.assertEqual(rows(renamed, search), ["R7 | driversAndDrills | false", *library])
        self.assertEqual(rows(original, evidence), ["T101"])
        self.assertEqual(rows(renamed, evidence), ["T101"])
        repair_pass = renamed.replace(":passedWoodTest false", ":passedWoodTest true")
        self.assertEqual(rows(repair_pass, search), ["R7 | driversAndDrills | true", *library])
        self.assertEqual(rows(repair_pass, evidence), ["T101"])

        recorded = renamed + "\n:T103 :passedWoodTest true ."
        quoted = renamed + '\n:T103 :passedWoodTest "true" .'
        self.assertEqual(rows(recorded, search), rows(quoted, search))
        self.assertEqual(rows(recorded, evidence), ["T101", "T103"])
        self.assertEqual(rows(quoted, evidence), ["T101"])

        diagnostic = self.save("result-types.rq", types)
        xsd = "http://www.w3.org/2001/XMLSchema#"
        for source, kind in [(recorded, "boolean"), (quoted, "string")]:
            with self.subTest(kind=kind):
                self.assertEqual(rows(source, diagnostic), [
                    f"T101 | true | {xsd}boolean",
                    f"T103 | true | {xsd}{kind}",
                ])

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run the repair assessment")
    def test_repair_evidence(self):
        clinic = HERE / "model-clinic"
        source = (clinic / "solution.ttl").read_text(encoding="utf-8")
        _, direct, lost, swapped = blocks("11b", "turtle")
        request = self.save("clinic.rq", blocks("11b", "sparql")[0])
        drill = ":drill a owl:NamedIndividual, :Tool ; :hasTicket :job7 ."
        self.assertEqual(source.count(drill), 1)
        note = """
[] a owl:Axiom ; owl:annotatedSource :drill ; owl:annotatedProperty :hasTicket ;
   owl:annotatedTarget :job7 ; rdfs:comment "Original record" .
"""
        for case, data, failed, tickets in [
            ("starter", (self.study / "repair.ttl").read_text(encoding="utf-8"), "BCEF", ["job7"]),
            ("solution", source, "", ["job7"]),
            ("annotated link", source + note, "", ["job7"]),
            ("asserted answer", source + direct, "I", ["job7"]),
            ("lost link", source.replace(drill, lost), "HI", []),
            ("wrong ticket", source.replace(drill, swapped), "H", ["job8"]),
            ("inferred ticket type", source.replace(", :Ticket .", " .") +
             ":hasTicket rdfs:range :Ticket .", "H", []),
            ("inferred drill type", source.replace(", :Tool ; :hasTicket", " ; :hasTicket") +
             ":hasTicket rdfs:domain :Tool .", "H", ["job7"]),
            ("inferred saw type", source.replace(":saw a owl:NamedIndividual, :Tool .",
                                                   ":saw a owl:NamedIndividual, :MobileBench ."), "H", ["job7"]),
        ]:
            with self.subTest(case=case):
                path = self.save("clinic.ttl", data)
                result = self.run_case("java", "-cp", JAR, clinic / "CheckRepair.java", path,
                                       success=not failed)
                self.assertEqual(re.findall(r"^FAIL ([A-I])\.", result, re.M), list(failed))
                self.assertEqual(re.findall(r"^(?:PASS|FAIL) ([A-I])\.", result, re.M), list("ABCDEFGHI"))
                self.assertEqual("Missing assertion" in result, "H" in failed)
                rows = self.practice("query", path, request).splitlines()[1:-1]
                self.assertEqual(rows, ["https://example.org/clinic#" + name for name in tickets])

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

    def review_models(self):
        source, = blocks("11", "turtle")
        self.assertEqual(source.count("rdfs:subClassOf"), 1)
        equivalent = source.replace("rdfs:subClassOf", "owl:equivalentClass")
        self.assertEqual(equivalent.count(", lib:NoPaymentHold"), 1)
        yield "triggers", source, True, "UNKNOWN"
        yield "exhaustive", equivalent, False, "YES"
        yield "hold unknown", equivalent.replace(", lib:NoPaymentHold", ""), False, "UNKNOWN"

    def test_review_queue(self):
        queue = blocks("11", "sparql")[1]
        request = self.save("review.rq", queue)
        reason = self.save("reason.rq", queue.replace("lib:ManualReview", "lib:AddressConflict"))
        prefix = "https://example.org/ontology-course/library#order"
        for case, model, _, _ in self.review_models():
            with self.subTest(case=case):
                path = self.save("review.ttl", model)
                for query, flags, orders in [(request, [], "B"), (request, ["--rl"], "AB"),
                                             (reason, ["--rl"], "A")]:
                    output = self.practice("query", path, query, *flags)
                    self.assertEqual(output.splitlines()[1:-1], [prefix + order for order in orders])

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run profile checks and HermiT")
    def test_review_profiles(self):
        def profile(path, name, allowed):
            report = self.run_case("java", "-jar", JAR, "validate-profile", "--profile", name,
                                   "--input", path, success=allowed)
            self.assertIn(f"OWL 2 {name} Profile Report", report)
            if not allowed:
                self.assertIn("NOT in profile", report)
                self.assertIn("ObjectUnionOf", report)
                self.assertIn("EquivalentClasses", report)

        profile(self.study / "library.ttl", "RL", False)
        for case, model, allowed, expected in self.review_models():
            with self.subTest(case=case):
                path = self.save("review.ttl", model)
                profile(path, "DL", True)
                profile(path, "RL", allowed)
                answer = self.run_case("java", "-cp", JAR, HERE / "Probe.java", path,
                                       "orderB", "a", "AddressConflict")
                self.assertIn(expected + " /", answer)

    def test_course_registration(self):
        _, facts, shape, registration = blocks("15", "turtle")
        query = blocks("15", "sparql")[-1]
        shapes = self.save("staffing.ttl", shape)
        request = self.save("teacher.rq", query)
        ns = "https://example.org/campus#"
        for snapshot, section, teacher in [
            (facts, "SP1", "Lin"),
            (facts.replace(":offering :SP1", ":offering :SP2"), "SP2", "Kim"),
            (facts.replace("; :teacher :Lin", ""), "SP1", None),
        ]:
            data = self.save("campus.ttl", snapshot)
            result = self.practice("query", data, request)
            self.assertIn("行数 = 1", result)
            expected = ns + teacher if teacher else "—"
            self.assertIn(f"{ns}Mia | {ns}{section} | {expected}", result)
            report = self.run_case(sys.executable, "-m", "pyshacl", "-s", shapes, data,
                                   success=teacher is not None)
            if not teacher:
                self.assertIn("MinCountConstraintComponent", report)
                self.assertIn("SP1", report)

        # A course and term can match two sections even with valid input.
        wrong = query.replace("?section :teacher", "?other :course ?course ; :term ?term ; :teacher")
        result = self.practice("query", self.save("campus.ttl", facts), self.save("wrong.rq", wrong))
        self.assertIn("行数 = 2", result)
        for teacher in ("Lin", "Kim"):
            self.assertIn(f"{ns}Mia | {ns}SP1 | {ns}{teacher}", result)

        # The teacher check alone never visits an untyped section referenced by R7.
        missing = self.save("campus.ttl", facts.replace(":offering :SP1", ":offering :SP3"))
        self.assertIn("行数 = 0", self.practice("query", missing, request))
        validate = (sys.executable, "-m", "pyshacl", "-s", shapes, missing)
        self.assertIn("Conforms: True", self.run_case(*validate))
        self.save("staffing.ttl", shape + "\n" + registration)
        report = self.run_case(*validate, success=False)
        for detail in ("ClassConstraintComponent", ":R7", ":offering", ":SP3"):
            self.assertIn(detail, report)
        self.save("campus.ttl", facts)
        self.assertIn("Conforms: True", self.run_case(*validate))

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_loan_evidence(self):
        source = (self.study / "library.ttl").read_text(encoding="utf-8")
        negative, positive, limit, desk, link = blocks("03", "turtle")
        self.assertEqual(source.count(negative), 1)
        neither = source.replace(negative, "")
        request = self.save("wrench.rq", blocks("03", "sparql")[0])
        limited = neither + "\n" + limit
        different = ";\n    owl:differentFrom lib:drill ."
        disjoint = ";\n    owl:disjointWith lib:PowerTool ."
        self.assertEqual(limited.count(different), 1)
        self.assertEqual(limited.count(disjoint), 1)
        indirect = limited.replace(different, " .")
        desk_record = neither + "\n" + desk + "\n"
        for case, model, rows, answer in [
            ("negative", source, 0, "NO"),
            ("neither", neither, 0, "UNKNOWN"),
            ("positive", neither + "\n" + positive, 1, "YES"),
            ("both", source + "\n" + positive, 1, "INCONSISTENT"),
            ("single tool", limited, 0, "NO"),
            ("disjoint types only", indirect, 0, "NO"),
            ("explicit difference only", limited.replace(disjoint, " ."), 0, "NO"),
            ("neither proof of difference", indirect.replace(disjoint, " ."), 0, "UNKNOWN"),
            ("desk only", desk_record, 0, "UNKNOWN"),
            ("same loan", desk_record + link, 0, "YES"),
            ("same loan with negative", desk_record + link + "\n" + negative, 0, "INCONSISTENT"),
            ("unverified link with negative", desk_record + negative, 0, "NO"),
        ]:
            with self.subTest(case=case):
                path = self.save("evidence.ttl", model)
                result = self.practice("query", path, request)
                self.assertEqual(result.splitlines()[-1], f"rows / 行数 = {rows}")
                self.assertEqual("#loan17" in result, bool(rows))
                output = self.run_case("java", "-cp", JAR, HERE / "Probe.java", path,
                                       "loan17", "forTool", "wrench", success=answer != "INCONSISTENT")
                self.assertIn(answer + " /", output)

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
    def test_complement_scope(self):
        source = (self.study / "library.ttl").read_text(encoding="utf-8")
        _, original, shortcut = blocks("08", "turtle")
        self.assertEqual(source.count(original), 1)
        _, commands = blocks("08", "sh")
        self.assertEqual(len(commands.splitlines()), 5)
        probe = ("java", "-cp", JAR, HERE / "Probe.java", self.study / "scope.ttl")

        def check(model, answers):
            self.save("scope.ttl", model)
            for command, expected in zip(commands.splitlines(), answers, strict=True):
                prefix = "java -cp study/robot.jar examples/Probe.java study/scope.ttl "
                self.assertTrue(command.startswith(prefix))
                question = command.removeprefix(prefix)
                with self.subTest(question=question, expected=expected):
                    self.assertIn(expected + " /", self.run_case(*probe, *question.split()))

        check(source, ["YES", "NO", "UNKNOWN", "NO", "NO"])
        check(source.replace(original, shortcut), ["YES", "NO", "UNKNOWN", "NO", "YES"])
        lone_operand = original.replace("            lib:Tool\n", "")
        for model, diagnostic in [
            (source.replace(original, lone_operand), "Not enough operands"),
            (source + "\n" + shortcut, "INCONSISTENT"),
        ]:
            self.save("scope.ttl", model)
            output = self.run_case(*probe, "eastSite", "a", "NonPowerTool", success=False)
            self.assertIn(diagnostic, output)

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_second_site(self):
        _, only, sites, some, negative, positive = blocks("08b", "turtle")
        self.assertEqual(some.replace("someValuesFrom", "allValuesFrom"), only)
        query, = blocks("08b", "sparql")
        request = self.save("listed.rq", query)
        source = (self.study / "library.ttl").read_text(encoding="utf-8") + "\n" + sites
        for case, additions, expected, listed in [
            ("initial", [], "UNKNOWN", ["eastSite"]),
            ("some", [some], "UNKNOWN", ["eastSite"]),
            ("only", [only], "YES", ["eastSite"]),
            ("conflict", [only, negative], "INCONSISTENT", ["eastSite"]),
            ("negative", [some, negative], "NO", ["eastSite"]),
            ("negative removed", [some], "UNKNOWN", ["eastSite"]),
            ("explicit", [some, positive], "YES", ["depot", "eastSite"]),
        ]:
            with self.subTest(case=case):
                path = self.save("two-sites.ttl", "\n".join([source, *additions]))
                result = self.practice("query", path, request)
                rows = [f"https://example.org/ontology-course/library#{name}" for name in listed]
                self.assertEqual(result.splitlines(), ["place", *rows, f"rows / 行数 = {len(rows)}"])
                if case == "only":
                    expanded = self.practice("query", path, request, "--rl")
                    self.assertEqual([line.split("#")[-1] for line in expanded.splitlines()[1:-1]],
                                     ["depot", "eastSite"])
                    self.assertEqual(self.practice("query", path, request), result)
                probe = self.run_case("java", "-cp", JAR, HERE / "Probe.java", path,
                                      "depot", "a", "BranchSite", success=expected != "INCONSISTENT")
                self.assertIn(expected + " /", probe)

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_site_count(self):
        _, exact, shape = blocks("08c", "turtle")
        minimum = exact.replace("owl:qualifiedCardinality", "owl:minQualifiedCardinality")
        source = (self.study / "library.ttl").read_text(encoding="utf-8")
        shapes = self.save("site-shape.ttl", shape)
        east = "lib:unlocatedTool lib:keptAt lib:eastSite ."
        depot = "lib:unlocatedTool lib:keptAt lib:depot ."
        different = "lib:depot owl:differentFrom lib:eastSite ."
        for case, additions, violation, identity in [
            ("missing", [exact], "MinCount", "UNKNOWN"),
            ("one", [exact, east], None, "UNKNOWN"),
            ("duplicate", [exact, east, east], None, "UNKNOWN"),
            ("two IDs", [exact, east, depot], "MaxCount", "YES"),
            ("no upper bound", [minimum, east, depot], "MaxCount", "UNKNOWN"),
            ("distinct sites", [minimum, east, depot, different], "MaxCount", "NO"),
            ("conflict", [exact, east, depot, different], "MaxCount", "INCONSISTENT"),
            ("old link removed", [exact, east, different], None, "NO"),
        ]:
            with self.subTest(case=case):
                path = self.save("site-count.ttl", "\n".join([source, *additions]))
                report = self.run_case(sys.executable, "-m", "pyshacl", "-i", "none", "-s",
                                       shapes, path, success=violation is None)
                self.assertIn(f"Conforms: {violation is None}", report)
                if violation:
                    for field in (violation + "ConstraintComponent", "Focus Node: lib:unlocatedTool",
                                  "Result Path: lib:keptAt", "Results (1)"):
                        self.assertIn(field, report)
                probe = ("java", "-cp", JAR, HERE / "Probe.java", path)
                answer = self.run_case(*probe, "depot", "same", "eastSite",
                                       success=identity != "INCONSISTENT")
                self.assertIn(identity + " /", answer)
                if case == "missing":
                    self.assertIn("YES /", self.run_case(*probe, "unlocatedTool", "a", "StoredTool"))
                    self.assertIn("UNKNOWN /", self.run_case(*probe, "unlocatedTool", "keptAt", "eastSite"))

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_inventory_states(self):
        enum, distinct, scan, shape, assumptions, four, stale = blocks("08d", "turtle")
        source = (self.study / "library.ttl").read_text(encoding="utf-8")
        for snippet in (enum, distinct):
            self.assertIn(snippet, source)
        three = "( lib:onShelf lib:checkedOut lib:underRepair )"
        listed = source.replace(enum, enum.replace(three, four))
        separate = listed.replace(distinct, distinct.replace(three, four))
        updated = shape.replace(three, four)
        first = assumptions.splitlines()[0]
        field = "lib:currentState lib:awaitingInspection"
        for case, model, facts, rule, identity, error in [
            ("new name", source, scan, shape, "UNKNOWN", "In"),
            ("one left", source, scan + "\n" + first, shape, "YES", "In"),
            ("none left", source, scan + "\n" + assumptions, shape, "INCONSISTENT", "In"),
            ("oneOf", listed, scan, shape, "UNKNOWN", "In"),
            ("AllDifferent", separate, scan, shape, "NO", "In"),
            ("sh:in", separate, scan, updated, "NO", None),
            ("two definitions", separate + "\n" + stale, scan, updated, "INCONSISTENT", None),
            ("old code", separate, scan.replace(field, "lib:currentState lib:underRepair"), updated, "NO", None),
            ("typo", separate, scan.replace(field, "lib:currentState lib:awaitingInspectoin"), updated, "NO", "In"),
            ("absent", separate, scan.rsplit("\n", 1)[0], updated, "NO", "MinCount"),
        ]:
            with self.subTest(case=case):
                path = self.save("state.ttl", model + "\n" + facts)
                shapes = self.save("state-shape.ttl", rule)
                answer = self.run_case("java", "-cp", JAR, HERE / "Probe.java", path,
                                       "awaitingInspection", "same", "underRepair",
                                       success=identity != "INCONSISTENT")
                self.assertIn(identity + " /", answer)
                report = self.run_case(sys.executable, "-m", "pyshacl", "-i", "none", "-s",
                                       shapes, path, success=error is None)
                self.assertIn(f"Conforms: {error is None}", report)
                if error:
                    for part in (error + "ConstraintComponent", "Focus Node: lib:drill",
                                 "Result Path: lib:currentState", "Results (1)"):
                        self.assertIn(part, report)
                if error == "In":
                    self.assertIn("Value Node: " + facts.splitlines()[2].split()[2], report)

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_coverage_paths(self):
        _, managers, west, _ = blocks("09", "turtle")
        pair, evidence, _, _ = blocks("09", "sh")
        jo, mei = pair.splitlines()
        east_edge, west_edge, normal, dispatch = evidence.splitlines()
        source = (self.study / "library.ttl").read_text(encoding="utf-8")
        east = source + "\n" + managers
        both = east + "\n" + west
        prefix = "java -cp study/robot.jar examples/Probe.java study/coverage.ttl "

        def check(case, model, expected):
            path = self.save("coverage.ttl", model)
            for command, answer in expected:
                with self.subTest(case=case, command=command):
                    self.assertTrue(command.startswith(prefix))
                    result = self.run_case("java", "-cp", JAR, HERE / "Probe.java", path,
                                           *command.removeprefix(prefix).split(),
                                           success=answer != "INCONSISTENT")
                    self.assertIn(answer + " /", result)

        check("east only", east, [(jo, "YES"), (mei, "UNKNOWN")])
        check("west added", both, [(jo, "YES"), (mei, "YES"), (east_edge, "YES"),
                                   (west_edge, "YES"), (normal, "NO"), (dispatch, "UNKNOWN")])
        check("two normal sites", east + "\n" + west.replace("keptAt", "normallyKeptAt"),
              [(jo, "INCONSISTENT")])
        check("no subproperty", both.replace(";\n    rdfs:subPropertyOf lib:keptAt .", " ."),
              [(jo, "UNKNOWN"), (mei, "YES")])
        check("no inverse", both.replace(";\n    owl:inverseOf lib:stores .", " ."),
              [(jo, "UNKNOWN"), (mei, "UNKNOWN"), (west_edge, "UNKNOWN")])
        check("wrong order", both.replace("lib:managesSite lib:stores", "lib:stores lib:managesSite"),
              [(jo, "UNKNOWN"), (mei, "UNKNOWN"), (west_edge, "YES")])

    def test_coverage_scope(self):
        commands = blocks("09", "sh")[2].splitlines()
        for command, line in zip(commands, ("SO-1042/10", "SO-1042/20"), strict=True):
            args = ["--line", line, "--draft", "--lang", "en"]
            self.assertEqual(command.split(), ["python", "examples/fulfillment/run.py", *args])
            allowed = line == "SO-1042/10"
            result = self.run_case(sys.executable, HERE / "fulfillment/run.py", *args, success=allowed)
            if allowed:
                self.assertIn("read_order → check_stock → draft", result)
                self.assertIn("proposed 6", result)
                self.assertIn("Draft for approval", result)
            else:
                self.assertEqual(result.strip(), "STOP NOT_IN_SCOPE")

    def duration_cases(self):
        _, record, shape, extra, actual, functional = blocks("10", "turtle")
        source = (self.study / "library.ttl").read_text(encoding="utf-8")
        self.assertEqual(source.count(record), 1)
        self.save("short-form.ttl", shape)
        empty = "lib:loan18 a owl:NamedIndividual, lib:Loan ."
        for case, replacement, answer, violations in [
            ("plan only", record, "UNKNOWN", ["MaxInclusive"]),
            ("mixed fields", record + "\n" + extra, "YES", ["MaxCount", "MaxInclusive"]),
            ("separate fields", record + "\n" + actual, "UNKNOWN", ["MaxInclusive"]),
            ("functional", record + "\n" + functional, "NO", ["MaxInclusive"]),
            ("conflicting values", "\n".join([record, functional, extra]), "INCONSISTENT",
             ["MaxCount", "MaxInclusive"]),
            ("below minimum", record.replace("25", "0"), "UNKNOWN", ["MinInclusive"]),
            ("lower endpoint", record.replace("25", "1"), "YES", []),
            ("upper endpoint", record.replace("25", "24"), "YES", []),
            ("string", record.replace("25", '"24"'), "INCONSISTENT",
             ["Datatype", "MinInclusive", "MaxInclusive"]),
            ("missing", empty, "UNKNOWN", ["MinCount"]),
        ]:
            path = self.save("hours.ttl", source.replace(record, replacement))
            yield case, path, answer, violations

    def test_duration_form(self):
        for case, path, _, violations in self.duration_cases():
            with self.subTest(case=case):
                report = self.run_case(sys.executable, "-m", "pyshacl", "-i", "none", "-s",
                                       self.study / "short-form.ttl", path, success=not violations)
                self.assertIn(f"Conforms: {not violations}", report)
                self.assertCountEqual(re.findall(r"Violation in (\w+)ConstraintComponent", report), violations)
                if violations:
                    self.assertIn("Focus Node: lib:loan18", report)
                    self.assertIn("Result Path: lib:durationHours", report)

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_duration_membership(self):
        for case, path, answer, _ in self.duration_cases():
            with self.subTest(case=case):
                result = self.run_case("java", "-cp", JAR, HERE / "Probe.java", path,
                                       "loan18", "a", "ShortLoan", success=answer != "INCONSISTENT")
                self.assertIn(answer + " /", result)

    @unittest.skipUnless(JAR.is_file(), "Set ROBOT_JAR to run HermiT")
    def test_north(self):
        shutil.copyfile(JAR, self.study / "robot.jar")
        model = (self.study / "north.ttl").read_text(encoding="utf-8") + blocks("15", "turtle")[0]
        path = self.save("north.ttl", model)
        for name, query in zip(("north.rq", "types.rq"), blocks("15", "sparql")[:2], strict=True):
            self.save(name, query)
        shape = (self.study / "north-shapes.ttl").read_text(encoding="utf-8")
        shape = shape.replace("/tool-library#", "/ontology-course/library#")
        shape = shape.replace("targetClass lib:Tool", "targetNode lib:saw")
        shape = "\n".join(line for line in shape.splitlines()
                          if "sh:targetSubjectsOf" not in line and "sh:targetObjectsOf" not in line)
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
