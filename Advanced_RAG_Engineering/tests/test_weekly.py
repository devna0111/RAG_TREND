"""주차별 프로젝트의 파일 전달, 검색 판정, 정산표 편집을 외부 서비스 없이 검증한다."""

from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from rag_lab import weekly
from rag_lab.evaluation import Case


class WeeklyFilesTests(TestCase):
    def test_rebuild_all_weeks_without_opening_the_final_questions(self):
        with patch("rag_lab.evaluation.final_cases", side_effect=AssertionError), redirect_stdout(StringIO()):
            weekly.verify_examples()

    def test_regenerate_and_resume_from_persisted_data(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            first = weekly.run_week(1, run_dir=path)
            before = first.read_bytes()
            weekly.run_week(1, run_dir=path)
            self.assertEqual(first.read_bytes(), before)
            second = weekly.run_week(2, run_dir=path)
            self.assertEqual(
                json.loads(second.read_text(encoding="utf-8"))["previous_sha256"],
                json.loads(first.read_text(encoding="utf-8"))["sha256"],
            )
            _, history = weekly.study(3, run_dir=path)
            self.assertEqual(list(history), [1, 2])

    def test_missing_or_altered_artifact_does_not_fall_back_to_an_example(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            with self.assertRaises(FileNotFoundError):
                weekly.run_week(2, run_dir=path)
            previous = weekly.run_week(1, run_dir=path)
            record = json.loads(previous.read_text(encoding="utf-8"))
            record["data"]["documents"]["D02"] = "검토되지 않은 수정"
            previous.write_text(json.dumps(record), encoding="utf-8")
            altered = previous.read_bytes()
            with self.assertRaisesRegex(ValueError, "01주차"):
                weekly.run_week(2, run_dir=path)
            with self.assertRaises(FileExistsError):
                weekly.run_week(1, run_dir=path)
            self.assertEqual(previous.read_bytes(), altered)
            self.assertFalse((path / "week02.json").exists())

    def test_two_valid_files_from_different_experiments_do_not_mix(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            alternative = path / "changed"
            weekly.run_week(1, run_dir=path)
            weekly.run_week(2, run_dir=path)
            original = weekly.load_pipeline(1)
            changed = {**original.run({}), "note": "다른 실험"}
            with patch.object(original, "run", return_value=changed):
                other = weekly.run_week(1, run_dir=alternative)
            (path / "week01.json").write_bytes(other.read_bytes())
            with self.assertRaisesRegex(ValueError, "02주차"):
                weekly.run_week(3, run_dir=path)

    def test_preview_is_source_only(self):
        with patch("sys.argv", ["weekly", "--notebook", "07-01", "--show"]):
            with redirect_stdout(StringIO()) as out, patch.object(weekly, "study") as study:
                weekly.main()
            study.assert_not_called()
            self.assertIn("lab.plan_search", out.getvalue())

    def test_separate_holdout_does_not_replace_the_development_decision(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            for week in range(1, 9):
                snapshot = weekly.run_week(week, run_dir=path)
            before = snapshot.read_bytes()
            sample = Case("P1", "분실확인서 승인자는?", (frozenset({"D02"}),), 3)
            args = ["weekly", "--holdout", "--run-dir", folder]
            with patch("sys.argv", args), patch("rag_lab.evaluation.final_cases", return_value=[sample]):
                with redirect_stdout(StringIO()):
                    weekly.main()
            report = json.loads((path / "holdout.json").read_text(encoding="utf-8"))
            self.assertEqual(report["week08_sha256"], json.loads(before)["sha256"])
            self.assertEqual(list(report["data"]["trials"]), ["P1"])
            self.assertEqual(snapshot.read_bytes(), before)

    def test_state_consists_only_of_json_and_inputs_are_not_mutated(self):
        history = {}
        for week in weekly.WEEKS:
            with self.subTest(week=week):
                before = deepcopy(history)
                result = weekly.load_pipeline(week).run(history)
                self.assertEqual(history, before)
                history[week] = json.loads(json.dumps(result, allow_nan=False))
                self.assertEqual(history[week], result)


class TravelWorkflowTests(TestCase):
    def setUp(self):
        self.final, self.history = weekly.study(12)
        self.agent, self.grader = weekly.load_pipeline(7), weekly.load_pipeline(8)

    def test_group_missing_from_baseline_is_traced_to_the_source(self):
        h = self.history
        self.assertEqual(h[1]["paths"]["해외 영수증 분실"]["linked"], ["D04", "D05"])
        case = next(row for row in h[2]["cases"] if row["case_id"] == "Q02")
        first = h[3]["rankings"][h[3]["baseline"]]["Q02"][:case["k"]]
        missed = next(row for row in h[4]["missed_groups"] if row["case_id"] == "Q02")
        source = missed["sources"][0]
        self.assertNotIn(source["doc_id"], first)
        self.assertEqual(h[1]["documents"][source["doc_id"]], source["text"])
        recovered = next(r for r in h[5]["recovered_groups"] if r["case_id"] == "Q02")
        self.assertIn("local", recovered["recovered_by"])
        self.assertEqual(h[6]["next_actions"]["Q02"]["action"], "retry")
        self.assertEqual(h[6]["next_actions"]["Q05"]["action"], "hold")

    def test_unknown_query_does_not_match_a_generic_relation_word(self):
        graph = weekly.load_pipeline(5)
        for method in ("basic", "local", "global", "drift"):
            for question in ("", "사과"):
                with self.subTest(method=method, question=question):
                    self.assertEqual(graph.search_graph(question, self.history[4], method), [])

    def test_unverified_approver_never_reaches_the_workbook(self):
        h = self.history
        h[6]["validated"] = [r for r in h[6]["validated"] if r["relation"] != "승인자"]
        for week in range(7, 13):
            h[week] = weekly.load_pipeline(week).run(h)
        self.assertEqual(h[8]["answers"]["Q02"]["status"], "review")
        self.assertEqual(h[12]["changed_cells"], [])
        self.assertEqual(h[12]["workbook"], h[9]["workbook"])

    def test_first_search_and_second_call_failure_are_separate(self):
        h = self.history
        example = next(row for row in h[2]["cases"] if row["case_id"] == "Q02")
        calls = iter([["D01"], TimeoutError()])

        def tool(query):
            reply = next(calls)
            if isinstance(reply, TimeoutError):
                raise reply
            return reply

        trace = self.agent.answer(example["question"], h, variant="C", k=3, tool=tool)
        self.assertEqual(trace["status"], "partial")
        self.assertEqual(trace["searches"][1]["query"], h[6]["next_actions"]["Q02"]["query"])
        grade = self.grader.score_trial(example, trace, h[1]["documents"])
        self.assertEqual(grade["first_recall"], 0.5)
        self.assertTrue(grade["failed"])
        self.assertFalse(grade["passed"])

    def test_reject_forged_citation_and_incomplete_comparison(self):
        h = self.history
        for variant in h[7]["trials"]["Q02"].values():
            variant["citations"][0]["text"] = "재무팀이 승인한다."
        self.assertEqual(self.grader.run(h)["answers"]["Q02"], {"status": "review", "citations": []})
        del h[7]["trials"]["Q02"]["B"]
        with self.assertRaisesRegex(ValueError, "Q02"):
            self.grader.run(h)

    def test_holdout_uses_fixed_choice_and_labels_do_not_change_retrieval(self):
        h = self.history
        h[8]["selected"] = "A"
        first = Case("P1", "분실확인서 승인자는?", (frozenset({"D02"}),), 3)
        wrong = Case("P1", first.question, (frozenset({"D06"}),), first.k)
        report = self.grader.evaluate_holdout(h, [first])
        rescored = self.grader.evaluate_holdout(h, [wrong])
        self.assertEqual(report["selected"], "A")
        self.assertEqual(report["trials"], rescored["trials"])
        self.assertNotEqual(report["scores"], rescored["scores"])

    def test_only_evidence_backed_cells_change_and_formula_survives(self):
        h = self.history
        self.assertEqual([r["expected_won"] for r in h[10]["formula_trials"]], [120000, 122000, 120000])
        self.assertIn("Q05", h[11]["holds"])
        self.assertEqual(h[8]["selected"], h[9]["selected"])
        expected = deepcopy(h[9]["workbook"])
        for row, values in (
            ("1", ("분실확인서", "소속 부서장", "D01,D02")),
            ("2", ("현지 업체의 재발급 확인서", "해외사업팀장", "D04,D05")),
        ):
            for col, value in enumerate(values, start=4):
                expected["sheets"]["claims"]["cellData"][row][str(col)] = {"v": value}
        output = self.final.run(h)
        self.assertEqual(output["workbook"], expected)
        self.assertEqual(output["total"]["formula"], "=SUM(D2:D3)")
        self.assertEqual(output["total"]["expected_won"], 120000)

    def test_refusal_duplicate_and_stale_approval_have_no_side_effects(self):
        scenarios = self.final.run(self.history)["scenarios"]
        for name in ("read_only", "unsupported_limit", "duplicate", "rejected", "permission_denied",
                     "stale_version", "row_moved", "missing_approver", "payer_as_approver"):
            with self.subTest(name=name):
                self.assertEqual(scenarios[name]["changed_cells"], [])
        self.assertEqual(scenarios["duplicate"]["status"], "already_applied")

    def test_overseas_approval_cannot_be_relabelled_as_domestic(self):
        h = self.history
        fact = next(f for f in h[6]["validated"] if f["doc_id"] == "D05")
        fact["subject"] = "분실확인서"
        approval = next(c for c in h[8]["answers"]["Q02"]["citations"] if c["doc_id"] == "D02")
        approval.update(doc_id="D05", text=h[1]["documents"]["D05"])
        for week in range(9, 13):
            h[week] = weekly.load_pipeline(week).run(h)
        self.assertIn("annotation_mismatch", h[11]["holds"]["Q02"])
        self.assertFalse({"E2", "F2", "G2"}.intersection(h[12]["changed_cells"]))

    def test_boolean_is_not_a_workbook_version(self):
        state = self.final.initial_state(self.history)
        state["version"] = True
        approvals = {"Q02": self.history[11]["proposals"]["Q02"]["proposal_id"]}
        result = self.final.apply_review(self.history, state, approvals, can_edit=True)
        self.assertEqual(result["status"], "invalid_version")
        self.assertEqual(result["state"], state)
