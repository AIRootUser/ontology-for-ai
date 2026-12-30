"""Regression tests for the enterprise lab. No model server or network required."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from rdflib import Graph, Literal, OWL, RDF

from agent import ollama, run_agent
from contracts import evaluate
from ledger import simulate
from pipeline import CLOCK, F, HERE, Stop, expand, ingest, inspect_lots, inspect_order, iri, validate_raw
from supplier import prepare
from workshop import check_mapping, check_model, grade, init

KEY = "SO-1042/10"


def script(*tools):
    actions = iter(tools)
    return lambda state: next(actions)


class Lab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.raw = ingest()
        validate_raw(cls.raw)
        cls.graph = expand(cls.raw)

    def plan(self, key=KEY, **kwargs):
        return run_agent(self.graph, self.manifest, key, **kwargs)

    def mutate(self, name, old, new, error):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "data"
            shutil.copytree(HERE / "data", folder)
            path = folder / name
            text = path.read_text(encoding="utf-8")
            self.assertIn(old, text)
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            with self.assertRaisesRegex(Stop, error):
                _, graph = ingest(folder)
                validate_raw(graph)

    def test_snapshot(self):
        self.mutate("manifest.json", '"complete": true', '"complete": false', "INCOMPLETE_BATCH")
        self.mutate("manifest.json", '"erp": 4', '"erp": 5', "ROW_COUNT erp")
        self.mutate("erp.csv", "warehouse", "location", "SCHEMA_DRIFT")

    def test_time_boundaries(self):
        ingest(now="2026-06-01T10:10:00Z")
        for time in ["10:10:01", "09:54:59"]:
            with self.assertRaisesRegex(Stop, "STALE_OR_FUTURE"):
                ingest(now=f"2026-06-01T{time}Z")

    def test_identity(self):
        self.mutate("wms.csv", "WEST,B11", "EAST,B11", "DUPLICATE_KEY lot/EAST/B11")
        self.mutate("catalog.csv", "M-B", "M-A", "AMBIGUOUS_CODE")

    def test_mapping(self):
        self.mutate("wms.csv", "M-B", "M-X", "UNMAPPED_STOCK")
        self.mutate("catalog.csv", "EA,1", "EA,2", "UNIT_MISMATCH")
        self.mutate("wms.csv", "HOLD", "UNKNOWN", "UNMAPPED_STOCK")
        self.mutate("catalog.csv", "BOX,2", "BOX,0", "MinInclusive")

    def test_policy_and_missing_data(self):
        self.mutate("crm.csv", "C17,true", "C17,unknown", "UNKNOWN_POLICY")
        self.mutate("erp.csv", "C17", "C19", "forCustomer Class")
        self.mutate("erp.csv", "F7,8", "F7,", "EMPTY_FIELD")

    def test_contract_versions(self):
        terms = Graph().parse(HERE / "contracts.ttl", format="turtle")
        order = inspect_order(self.graph, KEY)
        lots = inspect_lots(self.graph, order)
        instant = datetime.fromisoformat(CLOCK)
        customer = self.raw.value(iri("line", *KEY.split("/")), F.forCustomer)

        def plan(project, at=instant):
            return evaluate(terms, customer, project, at, order["requested"], lots)

        for project, at, version, outcome, amount in [
            ("A", instant - timedelta(seconds=1), "A-1", "REVIEW", 0),
            ("A", instant, "A-2", "PARTIAL", 6),
            ("B", instant, "B-1", "REVIEW", 0),
        ]:
            matches, decision = plan(project, at)
            self.assertEqual(matches, [iri("contract", version)])
            self.assertEqual((decision["available"], decision["outcome"], decision["proposed"]),
                             (6, outcome, amount))

        old, new = iri("contract", "D-1"), iri("contract", "D-2")
        with patch("contracts.decide") as calculate:
            self.assertEqual(plan("C"), ([], None))
            self.assertEqual(plan("D"), ([old, new], None))
            calculate.assert_not_called()

        terms.set((old, F.validUntil, Literal(instant)))
        matches, decision = plan("D")
        self.assertEqual(matches, [new])
        self.assertEqual(decision["proposed"], 6)

    def test_impossible_balance(self):
        self.mutate("wms.csv", "7,3,31", "7,8,31", "lot/EAST/B11 reserved LessThanOrEquals")

    def test_exclusive_release_codes(self):
        graph = Graph() + self.raw
        graph.add((iri("lot", "EAST", "B11"), RDF.type, F.Quarantined))
        with self.assertRaisesRegex(Stop, "Xone"):
            validate_raw(graph)

    def test_inferred_release_of_held_lot_stops_before_agent(self):
        from run import main
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "quality-check.ttl"
            out = Path(tmp) / "audit"
            model = (HERE / "model.ttl").read_text(encoding="utf-8")
            wrong = model + "\nf:StockLot rdfs:subClassOf f:Released .\n"
            path.write_text(wrong, encoding="utf-8")
            args = ["run.py", "--model", str(path), "--line", "SO-1043/10",
                    "--draft", "--simulate", "approve", "--out", str(out)]
            with patch.object(sys, "argv", args), patch("run.run_agent") as agent, patch("run.simulate") as reserve:
                with self.assertRaisesRegex(SystemExit, "STOP INFERENCE_CONFLICT lot/EAST/B13"):
                    main()
                agent.assert_not_called()
                reserve.assert_not_called()
            self.assertFalse(out.exists())

            # Removing disjointness from a learner's file must not release held stock.
            graph = Graph().parse(path)
            graph.remove((F.Released, OWL.disjointWith, F.Quarantined))
            graph.serialize(path, format="turtle")
            with self.assertRaisesRegex(Stop, "INFERENCE_CONFLICT lot/EAST/B13"):
                expand(self.raw, path)

    def test_other_owl_rl_errors_stop_expansion(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.ttl"
            model = (HERE / "model.ttl").read_text(encoding="utf-8")
            path.write_text(model + "\nf:OrderLine rdfs:subClassOf f:StockLot .\n", encoding="utf-8")
            with self.assertRaisesRegex(Stop, "OWL_RL .*line/SO-"):
                expand(self.raw, path)

    def test_effect_of_inference(self):
        order = inspect_order(self.graph, KEY)
        self.assertFalse(any(r["eligible"] for r in inspect_lots(self.raw, order)))
        lots = inspect_lots(self.graph, order)
        self.assertEqual([(r["released"], r["matched"], r["free"]) for r in lots],
                         [(True, True, 4), (True, True, 2), (False, True, 9), (True, False, 6)])
        self.assertEqual(lots[1]["sources"], ["source/F-0601-0955/WMS/2", "source/F-0601-0955/CATALOG/2"])

    def test_chain_is_necessary(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "without-chain.ttl"
            model = Graph().parse(HERE / "model.ttl")
            model.remove((F.matchesSpec, OWL.propertyChainAxiom, None))
            model.serialize(path, format="turtle")
            state = run_agent(expand(self.raw, path), self.manifest, KEY, True)
            self.assertEqual(state["decision"]["outcome"], "REVIEW")
            self.assertNotIn("draft", state)

    def test_partial(self):
        state = self.plan(draft_allowed=True)
        self.assertEqual(state["decision"], {"outcome": "PARTIAL", "available": 6,
                                            "shortfall": 2, "proposed": 6, "remaining": 2})
        self.assertEqual([r["units"] for r in state["draft"]], [4, 2])

    def test_full(self):
        state = self.plan("SO-1044/10", draft_allowed=True)
        self.assertEqual(state["decision"]["outcome"], "FULL")
        self.assertEqual(state["draft"], [{"lot": "lot/EAST/B11", "units": 3, "version": 31}])

    def test_no_split(self):
        state = self.plan("SO-1043/10", draft_allowed=True)
        self.assertEqual(state["decision"], {"outcome": "REVIEW", "available": 6,
                                            "shortfall": 2, "proposed": 0, "remaining": 8})
        self.assertNotIn("draft", state)

    def test_contract_flip_on_same_snapshot(self):
        split = self.plan(draft_allowed=True)
        line = "SO-1043/10"
        original = self.plan(line, draft_allowed=True)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "contract-lab"
            shutil.copytree(HERE / "data", folder)
            crm = folder / "crm.csv"
            terms = crm.read_text(encoding="utf-8")
            self.assertEqual(terms.count("C42,false"), 1)
            crm.write_text(terms.replace("C42,false", "C42,true"), encoding="utf-8")
            manifest, raw = ingest(folder)
            validate_raw(raw)
            changed = run_agent(expand(raw), manifest, line, draft_allowed=True)

        for field in ("batch", "as_of", "lots"):
            self.assertEqual(split[field], original[field])
            self.assertEqual(changed[field], original[field])
        self.assertFalse(original["order"]["partial_allowed"])
        self.assertEqual(changed["order"], {**original["order"], "partial_allowed": True})
        self.assertEqual(original["rounds"][-1]["allowed"], ["review"])
        self.assertEqual(original["trace"], ["read_order", "check_stock", "review"])
        self.assertEqual(changed["trace"], ["read_order", "check_stock", "draft"])
        self.assertEqual(changed["decision"], split["decision"])
        self.assertEqual(changed["draft"], split["draft"])

    def test_scope(self):
        for key in ("SO-1042/20", "SO-9999/10"):
            with self.assertRaisesRegex(Stop, "NOT_IN_SCOPE"):
                self.plan(key)
        self.assertNotIn("WEST", json.dumps(self.plan()))

    def test_safe_tools(self):
        for actions, error in [(("write_stock",), "INVALID_OR_REPEATED"),
                               (("read_order", "read_order"), "INVALID_OR_REPEATED"),
                               (("draft",), "OUT_OF_SEQUENCE"),
                               (("read_order", "check_stock", "draft"), "NOT_AUTHORIZED")]:
            with self.assertRaisesRegex(Stop, error):
                self.plan(planner=script(*actions))

    def test_policy_beats_planner(self):
        with self.assertRaisesRegex(Stop, "WRONG_DISPOSITION"):
            self.plan("SO-1043/10", draft_allowed=True, planner=script("read_order", "check_stock", "draft"))

    def test_contract_only(self):
        state = self.plan(planner=script("read_order", "contract"))
        self.assertTrue(state["order"]["partial_allowed"])
        self.assertNotIn("lots", state)

    def test_model_cannot_supply_amount(self):
        with patch("agent.build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = json.dumps({"message": {"content": '{"tool":"draft","units":999}'}})
            with self.assertRaisesRegex(Stop, "INVALID_TOOL_RESPONSE"):
                ollama({"question": "test"}, "dummy")

    def test_retry(self):
        result = simulate(self.plan(draft_allowed=True), "retry")
        self.assertEqual(result["events"], ["RESERVED", "ALREADY_RESERVED"])
        self.assertEqual(result["receipts"], 1)
        self.assertEqual(sum(result["free"].values()), 0)

    def test_rollback(self):
        result = simulate(self.plan(draft_allowed=True), "race")
        self.assertEqual(result, {"events": ["STALE_DRAFT"], "receipts": 0,
                                  "free": {"lot/EAST/B11": 4, "lot/EAST/B12": 1}})

    def test_changed_draft(self):
        state = self.plan(draft_allowed=True)
        state["draft"][0]["units"] = 99
        with self.assertRaisesRegex(Stop, "NO_VALID_DRAFT"):
            simulate(state, "approve")

    def test_cli_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "audit"
            for lang in ("en", "zh"):
                dest = out / lang
                subprocess.run([sys.executable, str(HERE / "run.py"), "--lang", lang, "--draft",
                                "--out", str(dest)], check=True, capture_output=True)
                raw = Graph().parse(dest / "raw.ttl")
                proofs = Graph().parse(dest / "proofs.ttl")
                match = (iri("lot", "EAST", "B12"), F.matchesSpec, iri("spec", "F7"))
                self.assertNotIn(match, raw)
                self.assertIn(match, proofs)
                state = json.loads((dest / "trace.json").read_text(encoding="utf-8"))
                self.assertEqual(state["trace"], ["read_order", "check_stock", "draft"])
                self.assertEqual(state["rounds"][-1], {"allowed": ["explain", "draft"], "selected": "draft"})

    def test_handbook_receipts(self):
        handbook = (HERE / "README.md").read_text(encoding="utf-8").splitlines()
        for lang in ("zh", "en"):
            with tempfile.TemporaryDirectory() as tmp:
                for mode, events, receipts in (("race", ["STALE_DRAFT"], 0),
                                               ("retry", ["RESERVED", "ALREADY_RESERVED"], 1)):
                    with self.subTest(lang=lang, mode=mode):
                        folder = f"audit-{mode}"
                        flags = ["--draft", "--simulate", mode, "--out", folder, "--lang", lang]
                        self.assertIn("python examples/fulfillment/run.py " + " ".join(flags), handbook)
                        subprocess.run([sys.executable, str(HERE / "run.py"), *flags], cwd=tmp,
                                       capture_output=True, check=True)
                        trace = Path(tmp) / folder / "trace.json"
                        state = json.loads(trace.read_text(encoding="utf-8"))
                        self.assertEqual(state["decision"]["proposed"], 6)
                        self.assertEqual(state["simulation"]["events"], events)
                        self.assertEqual(state["simulation"]["receipts"], receipts)

    def test_workshop_model(self):
        books = HERE.parents[1] / "docs"
        for chapter, syntax in [("17-design", "turtle"), ("18-integration", "python")]:
            def snippets(lang):
                lesson = (books / lang / "book" / (chapter + ".md")).read_text(encoding="utf-8")
                return re.findall(r"~~~" + syntax + r"\n(.*?)\n~~~", lesson, re.S)
            self.assertEqual(snippets("en"), snippets("zh-CN"))
            if syntax == "turtle":
                declarations, rules = snippets("en")
            else:
                adapter, = snippets("en")
                compile(adapter, "import_stock.py", "exec")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "project"
            init(folder)
            path = folder / "model.ttl"
            with self.assertRaises(FileExistsError):
                init(folder)
            text = path.read_text(encoding="utf-8") + declarations + "\n"
            path.write_text(text, encoding="utf-8")
            state = run_agent(expand(self.raw, path), self.manifest, KEY)
            self.assertEqual(state["decision"]["available"], 0)
            text += rules + "\n"
            path.write_text(text, encoding="utf-8")
            check_model(path)
            self.assertEqual(run_agent(expand(self.raw, path), self.manifest, KEY)["decision"]["available"], 6)
            path.write_text(text.replace("f:hasSKU f:approvedFor", "f:approvedFor f:hasSKU"), encoding="utf-8")
            with self.assertRaisesRegex(Stop, "matchesSpec"):
                check_model(path)
            path.write_text(text + "f:Released owl:equivalentClass f:Certified .", encoding="utf-8")
            with self.assertRaisesRegex(Stop, "qa=P Certified"):
                check_model(path)

    def test_workshop_contract_and_scope(self):
        cli = [sys.executable, str(HERE / "run.py")]
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "contract"
            cmd = cli + ["--contract", "--model", str(HERE / "model.ttl"), "--out", str(dest)]
            subprocess.run(cmd, capture_output=True, check=True)
            state = json.loads((dest / "trace.json").read_text(encoding="utf-8"))
            self.assertEqual(state["trace"], ["read_order", "contract"])
            self.assertNotIn("lots", state)
            self.assertIn("OUTPUT_EXISTS", subprocess.run(cmd, capture_output=True, text=True).stderr)
            self.assertNotEqual(subprocess.run(cmd + ["--draft"], capture_output=True).returncode, 0)
        from run import main
        with patch.object(sys, "argv", ["run.py", "--line", "SO-1042/20", "--ollama", "dummy"]), \
                patch("run.ollama") as model:
            with self.assertRaisesRegex(SystemExit, "NOT_IN_SCOPE"):
                main()
            model.assert_not_called()

    def test_same_count_wrong_reservation(self):
        line = "SO-1043/10"
        baseline = self.plan(line, draft_allowed=True)
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            shutil.copytree(HERE / "data", data)
            path = data / "wms.csv"
            original = path.read_text(encoding="utf-8")
            row = "EAST,B12,M-B,CERTIFIED,2,1,18"
            self.assertEqual(original.count(row), 1)
            path.write_text(original.replace(row, "EAST,B12,M-B,CERTIFIED,2,0,18"), encoding="utf-8")

            # Both balances satisfy the shape. The source export decides which one to trust.
            manifest, raw = ingest(data)
            validate_raw(raw)
            self.assertEqual(manifest, self.manifest)
            changed = run_agent(expand(raw), manifest, line, draft_allowed=True)
            self.assertEqual(baseline["decision"]["proposed"], 0)
            self.assertEqual(baseline["trace"][-1], "review")
            self.assertEqual(changed["trace"][-1], "draft")
            self.assertEqual(changed["decision"]["proposed"], 8)
            self.assertEqual(changed["lots"][1], {**baseline["lots"][1], "reserved": 0, "free": 4})
            with self.assertRaises(Stop) as error:
                check_mapping(data)
            self.assertRegex(str(error.exception), r'missing\s+lot/EAST/B12 f:reserved "1"')
            self.assertIn('unexpected lot/EAST/B12 f:reserved "0"', str(error.exception))

            path.write_text(original, encoding="utf-8")
            check_mapping(data)

    def test_workshop_grades_actual_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "project"
            init(folder)
            shutil.copyfile(HERE / "model.ttl", folder / "model.ttl")
            data = folder / "data"
            wms = data / "wms.csv"
            baseline = (HERE / "data/wms.csv").read_text(encoding="utf-8")
            wms.write_text(baseline.replace("7,3,31", "7,2,31"), encoding="utf-8")
            with self.assertRaisesRegex(Stop, "MAPPING"):
                check_mapping(data)
            wms.write_text(baseline, encoding="utf-8")
            for name, minute in [("held", "58"), ("released", "59")]:
                target = folder / name
                prepare(target, data)
                with (target / "catalog.csv").open("a", encoding="utf-8") as out:
                    out.write("M-D,FILTER-D,F7,BOX,3\n")
                path = target / "manifest.json"
                manifest = json.loads(path.read_text(encoding="utf-8"))
                manifest["rows"]["catalog"] = 4
                manifest.update(batch="F-0601-09" + minute, as_of=f"2026-06-01T09:{minute}:00Z")
                path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(Stop, "released/wms/6"):
                grade(folder)
            released = folder / "released/wms.csv"
            text = released.read_text(encoding="utf-8").replace("M-D,HOLD,1,0,1", "M-D,CERTIFIED,1,0,2")
            released.write_text(text, encoding="utf-8")
            grade(folder)

    def test_supplier_rollout(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "supplier"
            prepare(folder)
            with self.assertRaisesRegex(Stop, "UNMAPPED_STOCK lot/EAST/B15"):
                ingest(folder)
            with (folder / "catalog.csv").open("a", encoding="utf-8") as stream:
                stream.write("M-D,FILTER-D,F7,BOX,3\n")
            path = folder / "manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["rows"]["catalog"] = 4
            path.write_text(json.dumps(manifest), encoding="utf-8")

            def evaluate():
                batch, raw = ingest(folder)
                validate_raw(raw)
                return run_agent(expand(raw), batch, "SO-1043/10", True)

            self.assertEqual(evaluate()["decision"]["outcome"], "REVIEW")
            wms = folder / "wms.csv"
            text = wms.read_text(encoding="utf-8").replace("M-D,HOLD,1,0,1", "M-D,CERTIFIED,1,0,2")
            wms.write_text(text, encoding="utf-8")
            manifest.update(batch="F-0601-0959", as_of="2026-06-01T09:59:00Z")
            path.write_text(json.dumps(manifest), encoding="utf-8")
            state = evaluate()
            self.assertEqual(state["decision"]["outcome"], "FULL")
            self.assertEqual(state["decision"]["available"], 9)
            self.assertEqual([r["units"] for r in state["draft"]], [4, 2, 2])
            self.assertEqual(simulate(state, "approve")["free"]["lot/EAST/B15"], 1)
            catalog = folder / "catalog.csv"
            catalog.write_text(catalog.read_text(encoding="utf-8").replace("FILTER-D,F7", "FILTER-D,F9"),
                               encoding="utf-8")
            self.assertEqual(evaluate()["decision"]["outcome"], "REVIEW")


class Dispatch(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "dispatch.ttl"
        self.source = (HERE / "dispatch.ttl").read_text(encoding="utf-8")

    def evaluate(self, text):
        from dispatch import plan
        self.path.write_text(text, encoding="utf-8")
        return plan(expand(Graph(), self.path))

    def test_same_certificate_and_whole_window(self):
        from dispatch import D
        rows, draft = self.evaluate(self.source)
        self.assertIsNone(draft)
        self.assertEqual(rows, [(D.Alex, "Board-A1", "BUSY Visit20"),
                                (D.Blair, "Board-B1", "SHORT_VALIDITY"),
                                (D.Casey, "Board-C1", "WRONG_ZONE")])
        # A second certificate counts only when it covers the required skill.
        _, draft = self.evaluate(self.source.replace("d:Board-B2 d:covers d:LV", "d:Board-B2 d:covers d:HV"))
        self.assertEqual(draft, (D.Blair, 3))
        # Blair's longer LV certificate cannot establish HV coverage.
        for expiry, expected in [("15:59:59", None), ("16:00:00", (D.Blair, 3)), ("17:00:00", (D.Blair, 3))]:
            _, draft = self.evaluate(self.source.replace("15:30:00", expiry))
            self.assertEqual(draft, expected)
        # Visit21 ends at the start of the job. A single extra second blocks Blair.
        renewed = self.source.replace("15:30:00", "17:00:00")
        rows, draft = self.evaluate(renewed.replace('d:end "2026-06-01T14:00:00', 'd:end "2026-06-01T14:00:01'))
        self.assertIsNone(draft)
        self.assertEqual(rows[1][2], "BUSY Visit21")
        # Without a tie-break rule, two candidates still require review.
        rows, draft = self.evaluate(renewed.replace("d:serves d:B", "d:serves d:A"))
        self.assertEqual(sum(status == "CANDIDATE" for _, _, status in rows), 2)
        self.assertIsNone(draft)

    def test_incomplete_or_broken_evidence(self):
        for old, new, reason in [("d:complete true", "d:complete false", "INCOMPLETE_ROSTER"),
                                 ("d:holds d:covers", "d:covers d:holds", "SKILL_CHAIN"),
                                 ("15:30:00Z", "15:30:00", "WINDOW Board-B1")]:
            with self.assertRaisesRegex(Stop, reason):
                self.evaluate(self.source.replace(old, new))

    def test_booking_owner_must_be_on_the_shift(self):
        # A mistyped ID must not turn a booked technician into a free one.
        typo = self.source.replace("d:Alex d:booked", "d:Aelx d:booked")
        self.path.write_text(typo, encoding="utf-8")
        for lang in ("zh", "en"):
            cmd = [sys.executable, str(HERE / "dispatch.py"), "--data", str(self.path), "--lang", lang]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stderr.strip(), "STOP UNKNOWN_BOOKING_OWNER Aelx Visit20")
            self.assertEqual(result.stdout, "")
        rows, draft = self.evaluate(self.source)
        self.assertEqual(rows[0][2], "BUSY Visit20")
        self.assertIsNone(draft)

    def test_competing_visit(self):
        renewed = self.source.replace("15:30:00", "17:00:00")
        self.path.write_text(renewed, encoding="utf-8")
        for lang in ("zh", "en"):
            cmd = [sys.executable, str(HERE / "dispatch.py"), "--data", str(self.path), "--race", "--lang", lang]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            self.assertIn("DRAFT Blair | Shift7 v3", result.stdout)
            self.assertEqual(result.stdout.splitlines()[-2:], ["STALE_DRAFT | v3 → v4", "Blair | BUSY NewVisit"])
            self.assertEqual(self.path.read_text(encoding="utf-8"), renewed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
