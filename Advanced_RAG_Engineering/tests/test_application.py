"""회복, 장애, 보류, 표의 단위와 검토한 변경 범위를 확인한다."""

from copy import deepcopy
from dataclasses import replace
from datetime import time
from unittest import TestCase
from unittest.mock import Mock, patch

from rag_lab.agent import run_agent
from rag_lab.correction import inspect_evidence, repair_query
from rag_lab.evaluation import abstention_score, development_cases
from rag_lab.integrated import evaluate_case, main, run_variant
from rag_lab.ontology import Fact
from rag_lab.routing import BASELINE, choose_route
from rag_lab.tables import lookup_limit
from rag_lab.verification import verify_fact
from rag_lab.workbook import load_workbook, preview_edit, propose_edit


QUESTION = "국내 영수증 분실 시 필요 서류와 승인자는?"


class AgentTests(TestCase):
    def test_adaptive_route_depends_on_words(self):
        self.assertEqual(choose_route("서식만 변경해 줘"), "format")
        self.assertEqual(choose_route("국내 출장비 한도는?"), BASELINE)
        self.assertEqual(choose_route("이 서류의 승인자는?"), "local")
        self.assertEqual(choose_route("두 서류의 승인자를 비교해 주세요"), "global")

    def test_recovery_does_not_confuse_regions_or_roles(self):
        found, missing = inspect_evidence(QUESTION, ["D01", "D04", "D05", "D06"])
        self.assertEqual([f.doc_id for f in found], ["D01"])
        self.assertEqual(repair_query(missing), "분실확인서 승인자")
        self.assertIsNone(repair_query([]))

    def test_structured_citation_requires_subject_and_condition(self):
        wrong = Fact("분실확인서", "승인자", "재무팀", "D06")
        self.assertEqual(verify_fact(wrong, ["D06"]), "unsupported")
        paid = Fact("출장비 지급", "지급 담당", "재무팀", "D06", "승인 완료 후")
        self.assertEqual(verify_fact(paid, []), "not_retrieved")
        self.assertEqual(verify_fact(replace(paid, condition=""), ["D06"]), "unsupported")
        self.assertEqual(verify_fact(paid, ["D06"]), "supported")

    def test_stops_as_soon_as_all_evidence_is_present(self):
        tool = Mock(return_value=["D01", "D02"])
        result = run_agent(QUESTION, tool, route="test")
        tool.assert_called_once_with(QUESTION)
        self.assertEqual(result["status"], "answered")
        self.assertEqual(result["stop_reason"], "evidence_complete")

    def test_additional_search_completes_evidence(self):
        tool = Mock(side_effect=[["D01", "D06", "D04"], ["D02", "D01"]])
        result = run_agent(QUESTION, tool, route="test")
        self.assertEqual(tool.call_count, 2)
        self.assertEqual(result["searches"][1]["query"], "분실확인서 승인자")
        self.assertEqual([c["source_ids"] for c in result["claims"]], [["D01"], ["D02"]])

    def test_repeated_or_unrelated_results_remain_partial(self):
        for hits, reason in [(["D01"], "no_new_evidence"), (["D05"], "search_budget_exhausted")]:
            tool = Mock(side_effect=[["D01"], hits])
            result = run_agent(QUESTION, tool, route="test")
            self.assertEqual(result["status"], "partial")
            self.assertEqual(result["stop_reason"], reason)
            self.assertEqual(len(result["claims"]), 1)
        with self.assertRaises(ValueError):
            run_agent(QUESTION, tool, route="test", budget=3)

    def test_first_and_second_timeout_are_not_successful_abstentions(self):
        for replies, status in [([TimeoutError()], "error"), ([["D01"], TimeoutError()], "partial")]:
            result = run_agent(QUESTION, Mock(side_effect=replies), route="test")
            self.assertEqual(result["status"], status)
            self.assertEqual(result["stop_reason"], "search_failed")
            self.assertFalse(abstention_score(status, []))

    def test_cannot_infer_a_daily_limit_from_a_deadline(self):
        result = run_variant("국내 출장 택시비의 하루 한도는?", "D")
        self.assertEqual(result["status"], "abstained")
        self.assertEqual(result["claims"], [])
        self.assertTrue(abstention_score(result["status"], []))

    def test_same_question_different_budgets(self):
        case = next(case for case in development_cases() if case.case_id == "Q02")
        rows = {key: evaluate_case(case, key) for key in "ABCD"}
        self.assertEqual(rows["A"]["status"], "partial")
        self.assertEqual(rows["C"]["status"], "answered")
        self.assertEqual(rows["A"]["first_recall"], rows["C"]["first_recall"])
        for key, row in rows.items():
            self.assertLessEqual(len(row["searches"]), 1 if key in "AB" else 2)

    def test_default_evaluation_never_opens_final_cases(self):
        with patch("sys.argv", ["integrated"]), patch("rag_lab.integrated.final_cases") as final:
            with patch("builtins.print") as output:
                main()
            final.assert_not_called()
            self.assertEqual(output.call_count, 20)


class TableTests(TestCase):
    def test_night_boundaries_and_units(self):
        for clock, cell in [(time(21, 59), "B2"), (time(22), "C2"), (time(5, 59), "C2"), (time(6), "B2")]:
            self.assertEqual(lookup_limit(2026, "국내", clock).cell, cell)
        current = lookup_limit(2026, "국내", time(22))
        previous = lookup_limit(2025, "국내", time(22))
        self.assertEqual((current.page, current.won, current.won - previous.won), ("P2", 35000, 5000))
        overseas = lookup_limit(2025, "해외", time(6))
        self.assertEqual((overseas.page, overseas.cell, overseas.won), ("P1", "B3", 40000))
        self.assertIsNone(lookup_limit(2026, "국내", time(22), period="하루"))

    def test_only_approved_cells_change_in_the_copy(self):
        book = load_workbook()
        proposal = propose_edit(book, "C-01")
        self.assertEqual(preview_edit(book, proposal, approved=False), book)
        expected = deepcopy(book)
        row = expected["sheets"]["claims"]["cellData"]["1"]
        row.update({"4": {"v": "분실확인서"}, "5": {"v": "소속 부서장"}, "6": {"v": "D01,D02"}})
        updated = preview_edit(book, proposal, approved=True)
        self.assertEqual(updated, expected)
        self.assertEqual(book, load_workbook())
        with self.assertRaises(ValueError):
            preview_edit(updated, proposal, approved=True)

    def test_moved_row_or_altered_proposal_stops_edit(self):
        book = load_workbook()
        proposal = propose_edit(book, "C-02")
        altered = replace(proposal, after=("재발급 확인서", "재무팀", "D04,D06"))
        with self.assertRaises(ValueError):
            preview_edit(book, altered, approved=True)
        rows = book["sheets"]["claims"]["cellData"]
        rows["1"], rows["2"] = rows["2"], rows["1"]
        with self.assertRaises(ValueError):
            preview_edit(book, proposal, approved=True)
