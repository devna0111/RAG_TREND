"""기초 파이프라인과 검색 실험의 입력·경계·출처를 확인한다."""

from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from rag_lab import COURSE, graph_search, tuning
from rag_lab.evaluation import development_cases, precision_at_k, recall_at_k
from rag_lab.foundations.pipeline import run_pipeline
from rag_lab.foundations.step_01_load_documents import Document, load_documents
from rag_lab.foundations.step_02_chunk_documents import chunk_document, chunk_documents
from rag_lab.foundations.step_03_embedding import embed
from rag_lab.foundations.step_04_vector_search import cosine, vector_search
from rag_lab.foundations.step_05_reranking import rerank
from rag_lab.foundations.step_06_generation import build_prompt
from rag_lab.graph_search import expand_neighbors, group_procedures
from rag_lab.hybrid import bm25, fuse_rankings, retrieve
from rag_lab.knowledge_graph import filter_versions, follow_path
from rag_lab.ontology import FACTS, Fact, allows_relation
from rag_lab.routing import BASELINE
from rag_lab.tuning import choose_method, compare_methods


class FoundationsTests(TestCase):
    def test_document_and_question_tables_are_separate(self):
        docs = load_documents()
        self.assertEqual(list(docs), [f"D{i:02}" for i in range(1, 7)])
        cases = development_cases()
        self.assertEqual([case.case_id for case in cases], [f"Q{i:02}" for i in range(1, 6)])
        for case in cases:
            self.assertNotIn(case.question, " ".join(docs.values()))
            self.assertTrue(all(group <= set(docs) for group in case.groups))

    def test_duplicate_or_missing_document_stops_loading(self):
        documents = load_documents()
        rows = [f"| {doc_id} | {text} |" for doc_id, text in documents.items()]
        # 학습계획 원본을 바꾸지 않고 임시 폴더에서 잘못된 표를 재현한다.
        with TemporaryDirectory() as folder:
            plan = Path(folder) / "학습계획.md"
            with patch("rag_lab.foundations.step_01_load_documents.COURSE", plan.parent):
                for case, data in [("중복", rows + rows[:1]), ("누락", rows[:-1])]:
                    with self.subTest(case=case):
                        plan.write_text("\n".join(data), encoding="utf-8")
                        with self.assertRaises(ValueError):
                            load_documents()

    def test_versioned_chunks_keep_order_and_source_positions(self):
        doc = Document(doc_id="D01", version="v2", text="가나다라\n마바사", metadata={"status": "공포"})
        parts = chunk_document(doc, size=4, overlap=1)
        self.assertEqual([p.chunk_id for p in parts], ["D01_v2_0000", "D01_v2_0001", "D01_v2_0002"])
        self.assertEqual([(p.start, p.end) for p in parts], [(0, 4), (3, 7), (6, 8)])
        for part in parts:
            self.assertEqual(part.text, doc.text[part.start:part.end])
        self.assertEqual(parts[0].text + "".join(p.text[1:] for p in parts[1:]), doc.text)
        first_version = chunk_documents({"D01": doc.text}, size=4, overlap=1)
        self.assertNotEqual(first_version[0].chunk_id, parts[0].chunk_id)

    def test_chunk_bounds_and_no_trailing_duplicate(self):
        docs = {"A": "가나다라마바사", "B": "", "C": "안녕"}
        parts = chunk_documents(docs, size=4, overlap=1)
        self.assertEqual([part.text for part in parts], ["가나다라", "라마바사", "안녕"])
        self.assertEqual([part.chunk_index for part in parts], [0, 1, 0])
        for part in parts:
            self.assertEqual(part.text, docs[part.doc_id][part.start:part.end])
        for size, overlap in [(4, 4), (5, -1), (0, 0)]:
            with self.assertRaises(ValueError):
                chunk_documents(docs, size=size, overlap=overlap)

    def test_embedding_and_cosine(self):
        self.assertEqual(embed("A a A"), {"aa": 2})
        self.assertAlmostEqual(cosine(embed("가나다"), embed("가나다")), 1)
        self.assertEqual(cosine(embed(""), embed("승인")), 0)
        self.assertEqual(cosine(embed("분실"), embed("잃어버림")), 0)

    def test_reranking_reorders_only_supplied_candidates(self):
        parts = chunk_documents({"A": "교통 요금", "B": "승인 절차"}, size=10, overlap=0)
        self.assertEqual(rerank("승인", parts), [parts[1], parts[0]])
        self.assertEqual(rerank("승인", parts[:1]), parts[:1])
        self.assertFalse(vector_search("일주일", parts))
        self.assertIn("승인 절차", build_prompt("누가?", parts))

    def test_pipeline_cites_positions_and_abstains_on_empty_search(self):
        self.assertIn("[D02 0:20]", run_pipeline("분실확인서 승인자", k=1))
        self.assertIn("보류", run_pipeline("연차휴가"))
        with self.assertRaises(ValueError):
            run_pipeline("", k=0)


class RetrievalTests(TestCase):
    def test_type_validity_does_not_guarantee_trust(self):
        self.assertTrue(all(allows_relation(fact) for fact in FACTS))
        self.assertFalse(allows_relation(Fact("분실확인서", "승인자", "재무팀", "D06")))
        incorrect = Fact("분실확인서", "승인자", "해외사업팀장", "D02")
        self.assertTrue(allows_relation(incorrect))
        self.assertNotIn(incorrect, FACTS)

    def test_graph_alias_preserves_the_original_name(self):
        relations = ["제출 필요", "승인자"]
        exact = follow_path("해외 영수증 분실", relations, aliases={})
        linked = follow_path("해외 영수증 분실", relations)
        self.assertEqual(len(exact), 1)
        self.assertEqual([f.doc_id for f in linked], ["D04", "D05"])
        self.assertEqual(linked[0].value, "현지 업체의 재발급 확인서")
        self.assertEqual(linked[-1].value, "해외사업팀장")
        with self.assertRaises(ValueError):
            follow_path("해외 영수증 분실", relations, facts=FACTS + tuple(exact))

    def test_version_before_top_k(self):
        ranking = ["V04", "V02", "V05", "V01", "V03", "V06"]
        day = date(2026, 7, 1)
        self.assertEqual(filter_versions(ranking[:3], day, "국내"), [])
        self.assertEqual(filter_versions(ranking, day, "국내"), ["V01", "V03", "V06"])
        self.assertEqual(filter_versions(ranking, date(2026, 6, 30), "국내"), ["V02", "V01", "V06"])
        self.assertEqual(filter_versions(ranking, day, "해외"), ["V05", "V06"])

    def test_graph_uses_only_available_neighbors(self):
        subset = [fact for fact in FACTS if fact.doc_id != "D02"]
        self.assertEqual(expand_neighbors(["D01"], facts=subset), ["D01"])
        self.assertEqual(expand_neighbors(["D01", "D01"]), ["D01", "D02"])
        self.assertEqual(group_procedures()["공통"], ["D06"])

    def test_hybrid_and_missing_candidates(self):
        self.assertEqual(bm25("사과", {"a": "우유", "b": "사과를 먹다"}), ["b"])
        self.assertEqual(fuse_rankings([["D01", "D04"], ["D02", "D01"]]), ["D01", "D02", "D04"])
        self.assertEqual(fuse_rankings([["B", "B", "A"], ["A"]]), ["A", "B"])
        for method in ("bm25", "vector", "rrf", "rerank"):
            self.assertEqual(retrieve("없는단어", method, {}), [])

    def test_development_selection_is_order_independent(self):
        scores = compare_methods()
        self.assertTrue(all(set(row) == {"Q01", "Q02", "Q03", "Q04"} for row in scores.values()))
        self.assertEqual(choose_method(scores), BASELINE)
        self.assertEqual(choose_method(dict(reversed(scores.items()))), BASELINE)

    def test_distinct_required_groups_and_duplicate_documents(self):
        groups = [{"A", "A2"}, {"B"}]
        self.assertEqual(recall_at_k(["A", "A2", "B"], groups, 2), 0.5)
        self.assertEqual(recall_at_k(["A", "A2", "B"], groups, 3), 1)
        self.assertEqual(precision_at_k(["A", "A"], {"A"}, 2), 0.5)
        self.assertIsNone(recall_at_k(["A"], [], 3))
        with self.assertRaises(ValueError):
            recall_at_k(["A"], [set()], 1)


class ReferenceCommandTests(TestCase):
    """참고 저장소를 받은 경우에만 실습서 03과 04의 명령 출력을 확인한다."""

    @skipUnless((COURSE / "[학습참고]" / "AutoRAG" / "legacy").is_dir(), "AutoRAG 미설치")
    def test_legacy_shows_stages_and_candidate_scores(self):
        with patch("sys.argv", ["tuning", "--legacy"]), redirect_stdout(StringIO()) as output:
            tuning.main()
        text = output.getvalue()
        self.assertIn("query_expansion\tQueryDecompose\t0.parquet", text)
        self.assertIn("2.parquet\tHyDE\t1.0\tFalse", text)
        self.assertNotIn("검색 기준 후보", text)

    @skipUnless((COURSE / "[학습참고]" / "graphrag" / "tests").is_dir(), "GraphRAG 미설치")
    def test_relation_uses_one_based_numbers_and_links_source_text(self):
        with patch("sys.argv", ["graph_search", "--relation", "1"]), redirect_stdout(StringIO()) as output:
            graph_search.main()
        self.assertIn("청크 0 이름 포함 True", output.getvalue())
        self.assertIn("Author: Charles Dickens", output.getvalue())
        self.assertIn("청크 38 이름 포함 False", output.getvalue())
        with redirect_stdout(StringIO()) as second:
            graph_search.print_sample_relation(2, full_text=True)
        self.assertIn("Illustrator: Arthur Rackham", second.getvalue())
        with self.assertRaises(ValueError):
            graph_search.print_sample_relation(0, full_text=False)
