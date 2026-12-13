"""세 가지 분할 방식의 원문 위치와 제목 보강 범위를 확인한다."""

from unittest import TestCase

from rag_lab.foundations.inspect_chunks import load_manual
from rag_lab.foundations.step_01_load_documents import Document
from rag_lab.foundations.step_02_chunk_documents import chunk_document
from rag_lab.foundations.step_04_vector_search import vector_search
from rag_lab.foundations.structured_chunking import chunk_recursively, split_by_priority


class StructuredChunkingTests(TestCase):
    def test_same_manual_for_three_methods(self):
        doc = load_manual()
        fixed = chunk_document(doc, size=64, overlap=0)
        recursive = chunk_recursively(doc, size=64)
        toc = chunk_recursively(doc, size=64, use_toc=True)
        for chunks in (fixed, recursive, toc):
            for index, chunk in enumerate(chunks):
                self.assertEqual(chunk.chunk_index, index)
                self.assertEqual(chunk.text, doc.text[chunk.start:chunk.end])
                self.assertTrue(0 < len(chunk.text) <= 64)
        for chunks in (fixed, recursive):
            self.assertEqual("".join(c.embedding_text for c in chunks), doc.text)
        body = "".join(line for line in doc.text.splitlines(keepends=True) if not line.startswith("#"))
        self.assertEqual("".join(c.text for c in toc), body)
        self.assertEqual([c.heading_path[-1] for c in toc], ["국내 영수증 분실", "해외 영수증 분실", "지급"])

    def test_repeated_text_keeps_offsets_and_parent_titles(self):
        doc = Document("D", "v2", "서문\n# 규정\n## 국내\n### 기한\n신청. 신청.\n## 해외\n신청.\n# 기타\n")
        chunks = chunk_recursively(doc, size=4, use_toc=True)
        self.assertEqual([c.heading_path for c in chunks], [
            (), ("규정", "국내", "기한"), ("규정", "국내", "기한"), ("규정", "해외"),
        ])
        self.assertEqual(chunks[1].end, chunks[2].start)
        self.assertEqual(chunks[2].chunk_id, "D_v2_0002")
        self.assertEqual(chunks[2].embedding_text, "규정 > 국내 > 기한\n신청.\n")
        self.assertEqual(vector_search("해외", chunks)[0][0], chunks[3])
        self.assertNotIn("해외", chunks[3].text)

    def test_priority_and_character_fallback(self):
        self.assertEqual(split_by_priority("가. 나. 다.", 5), ["가. ", "나. 다."])
        self.assertEqual(split_by_priority("ABCDEF", 3), ["ABC", "DEF"])
        for text in ("", "a\n\n\nb  c", "하나. 둘? 셋! 넷.", "가나다라"):
            doc = Document("D", "v1", text)
            for limit in range(1, 8):
                chunks = chunk_recursively(doc, size=limit, use_toc=True)
                self.assertEqual("".join(c.text for c in chunks), text)
                self.assertTrue(all(0 < len(c.text) <= limit for c in chunks))
        with self.assertRaises(ValueError):
            chunk_recursively(Document("D", "v1", ""), size=0, use_toc=True)
