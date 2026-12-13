"""저장된 모델 실습의 재현성, 실패 처리와 터미널 실행기를 네트워크 없이 검사한다."""

from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from rag_lab import practice
from rag_lab.evaluation import development_cases
from rag_lab.foundations import local_models
from rag_lab.foundations.embedding_snapshot import DATA, load_snapshot, write_snapshot
from rag_lab.foundations.local_rag import answer_with_sources, check_quotes, dense_cosine, quote_schema
from rag_lab.foundations.step_01_load_documents import load_documents


class ModelPracticeTests(TestCase):
    def test_replay_uses_the_same_inputs_ranking_and_prompt(self):
        documents = load_documents()
        vectors, queries = load_snapshot()
        self.assertEqual(list(vectors), list(documents))
        self.assertTrue(all(len(v) == 1024 for v in vectors.values()))
        records = json.loads((DATA / "responses.json").read_text(encoding="utf-8"))["runs"]
        cases = {case.case_id: case for case in development_cases()}
        self.assertCountEqual([row["id"] for row in records], cases.keys())
        self.assertEqual(queries.keys(), cases.keys())

        for record in records:
            case = cases[record["id"]]
            with self.subTest(question=case.case_id):
                encode = Mock(return_value=[queries[case.case_id], *vectors.values()])
                generate = Mock(return_value=record["raw"])
                result = answer_with_sources(case.question, documents, encode=encode, generate=generate, k=case.k)
                encode.assert_called_once_with([case.question, *documents.values()])
                self.assertEqual([doc for doc, _ in result["ranking"]], record["candidates"])
                prompt, = generate.call_args.args
                self.assertEqual(sha256(prompt.encode()).hexdigest(), record["prompt_sha256"])
                self.assertEqual(generate.call_args.kwargs["schema"], quote_schema(record["candidates"]))
                self.assertEqual(result["evidence"], json.loads(record["raw"])["evidence"])
                self.assertEqual(result["status"], "quoted" if result["evidence"] else "abstained")

    def test_snapshot_rejects_changed_inputs_and_mixed_vectors(self):
        lines = (DATA / "vectors.jsonl").read_text(encoding="utf-8").splitlines()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "changed.jsonl"
            row = json.loads(lines[1])
            changes = [{"id": "D01"}, {"sha256": ""}, {"model": "other"},
                       {"vector": [1.0]}, {"vector": [0] * 1024}, {"vector": [None] * 1024}]
            for change in changes:
                with self.subTest(field=next(iter(change))):
                    lines[1] = json.dumps({**row, **change})
                    path.write_text("\n".join(lines), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_snapshot(path)

    def test_snapshot_does_not_overwrite_a_previous_run(self):
        with TemporaryDirectory() as folder, patch("rag_lab.foundations.embedding_snapshot.embed_texts") as embed:
            path = Path(folder) / "my.jsonl"
            embed.side_effect = lambda texts, model: [[0.12345678, 1.0] for text in texts]
            write_snapshot(path, model="local")
            self.assertEqual(load_snapshot(path)[0]["D01"], [0.123457, 1.0])
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                write_snapshot(path, model="another")
            embed.assert_called_once()
            self.assertEqual(path.read_bytes(), before)

    def test_cosine_rejects_incomparable_vectors(self):
        self.assertAlmostEqual(dense_cosine([2, 0], [-1, 0]), -1)
        for vector in ([], [1], [0, 0], [float("nan"), 1]):
            with self.assertRaises(ValueError):
                dense_cosine([1, 1], vector)

    def test_one_unverified_quote_invalidates_the_whole_answer(self):
        context = {"doc": "신청 마감은 내일이다."}
        row = {"doc_id": "doc", "quote": "내일"}
        self.assertEqual(check_quotes({"evidence": [row, row]}, context), [row])
        for change in ({"doc_id": "other"}, {"quote": " "}, {"quote": "오늘"}, {"answer": "내일"}):
            with self.assertRaises(ValueError):
                check_quotes({"evidence": [row, {**row, **change}]}, context)

    def test_empty_search_bad_output_and_server_error_are_distinct(self):
        generate = Mock(return_value="{}")
        encode = Mock(return_value=[[1], [2]])
        result = answer_with_sources("담당?", {}, encode=encode, generate=generate)
        self.assertEqual(result["status"], "no_candidates")
        encode.assert_not_called()
        generate.assert_not_called()
        for raw in ("{}", "잘린 JSON", '{"evidence":[{"doc_id":"B","quote":"승인"}]}'):
            generate.return_value = raw
            result = answer_with_sources("담당?", {"A": "승인"}, encode=encode, generate=generate)
            self.assertEqual(result["status"], "invalid_output")
            self.assertEqual(result["evidence"], [])
        generate.side_effect = RuntimeError("서버 오류")
        with self.assertRaisesRegex(RuntimeError, "서버 오류"):
            answer_with_sources("담당?", {"A": "승인"}, encode=encode, generate=generate)

    def test_client_rejects_inconsistent_or_incomplete_responses(self):
        with patch.object(local_models, "_post") as post:
            for vectors in ([[1]], [[1], [2, 3]], [[True], [0]], [[1], [float("inf")]]):
                post.return_value = {"embeddings": vectors}
                with self.assertRaises(ValueError):
                    local_models.embed_texts(["질문", "원문"])
            post.return_value = {"done": True, "done_reason": "length", "message": {"content": "일부"}}
            with self.assertRaises(ValueError):
                local_models.generate_text("질문")
        with patch.object(local_models, "build_opener") as opener:
            opener.return_value.open.side_effect = TimeoutError("시간 초과")
            with self.assertRaisesRegex(RuntimeError, "Ollama embed"):
                local_models.embed_texts(["질문"])


class PracticeRunnerTests(TestCase):
    def test_published_lessons_can_be_found_by_number(self):
        lessons = practice.find_lessons()
        for unit in range(1, 12):
            count = 4 if unit <= 3 else 3
            for number in range(1, count + 1):
                self.assertIn(f"00-{unit:02}-{number:02}", lessons)
        for chapter in range(1, 13):
            for number in range(1, 6):
                self.assertIn(f"{chapter:02}-{number:02}", lessons)

    def test_preview_does_not_run_code_and_execution_ignores_saved_output(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "01_example.ipynb"
            cells = [
                {"cell_type": "markdown", "source": ["# 표 예제"]},
                {"cell_type": "code", "source": ["amount = 21\n"], "outputs": [{"text": ["과거 결과"]}]},
                {"cell_type": "code", "source": ["print(amount * 2)"]},
            ]
            path.write_text(json.dumps({"cells": cells}), encoding="utf-8")
            before = path.read_bytes()
            with redirect_stdout(StringIO()) as preview:
                practice.run_lesson(path, show_only=True)
            self.assertIn("print(amount * 2)", preview.getvalue())
            self.assertNotIn("42", preview.getvalue())
            with redirect_stdout(StringIO()) as output:
                practice.run_lesson(path, show_only=False)
            self.assertIn("42", output.getvalue())
            self.assertNotIn("과거 결과", output.getvalue())
            self.assertEqual(path.read_bytes(), before)
