"""세 가지 분할 방식의 원문 위치와 제목 보강 범위를 확인한다."""

from dataclasses import FrozenInstanceError, replace
from unittest import TestCase

from rag_lab.foundations.inspect_chunks import load_manual
from rag_lab.foundations.step_01_load_documents import Document
from rag_lab.foundations.step_02_chunk_documents import chunk_document
from rag_lab.foundations.step_04_vector_search import vector_search
from rag_lab.foundations.structured_chunking import (
    build_chunk_lookup,
    build_section_index,
    chunk_recursively,
    get_neighbor_chunks,
    split_by_priority,
)


class StructuredChunkingTests(TestCase):
    def test_manual_chunks_find_their_sections_without_parsing_again(self):
        doc = load_manual()
        sections, chunks = build_section_index(doc, size=42)
        self.assertEqual(len(sections), 3)
        self.assertEqual(len(chunks), 5)
        self.assertEqual(chunks, chunk_recursively(doc, size=42, use_toc=True))
        self.assertEqual(chunks[0].section_id, chunks[1].section_id)
        self.assertNotEqual(chunks[1].section_id, chunks[2].section_id)
        for child in chunks:
            parent = sections[child.section_id]
            self.assertEqual((parent.doc_id, parent.version), (doc.doc_id, doc.version))
            self.assertEqual(child.heading_path, parent.heading_path)
            self.assertTrue(parent.start <= child.start < child.end <= parent.end)
        domestic = sections[chunks[1].section_id]
        self.assertEqual((domestic.start, domestic.end), (28, 90))
        self.assertEqual(domestic.text, doc.text[domestic.start:domestic.end])
        self.assertEqual(domestic.text, chunks[0].text + chunks[1].text)

    def test_neighbor_links_stop_at_section_boundaries(self):
        sections, chunks = build_section_index(load_manual(), size=42)
        lookup = build_chunk_lookup(chunks)
        for section in sections.values():
            children = [c for c in chunks if c.section_id == section.section_id]
            self.assertEqual(section.text, "".join(c.text for c in children))
            self.assertIsNone(children[0].prev_chunk_id)
            self.assertIsNone(children[-1].next_chunk_id)
            for left, right in zip(children, children[1:]):
                self.assertEqual(left.next_chunk_id, right.chunk_id)
                self.assertEqual(right.prev_chunk_id, left.chunk_id)
        self.assertEqual(get_neighbor_chunks(lookup, chunks[1].chunk_id), chunks[:2])
        self.assertEqual(get_neighbor_chunks(lookup, chunks[2].chunk_id), chunks[2:4])
        self.assertEqual(get_neighbor_chunks(lookup, chunks[4].chunk_id), [chunks[4]])
        with self.assertRaises(FrozenInstanceError):
            chunks[1].next_chunk_id = chunks[2].chunk_id

    def test_bad_links_do_not_silently_mix_sections_or_drop_context(self):
        _, chunks = build_section_index(load_manual(), size=42)
        lookup = build_chunk_lookup(chunks)
        hit = chunks[1]
        lookup[hit.chunk_id] = replace(hit, next_chunk_id=chunks[2].chunk_id)
        with self.assertRaises(ValueError):
            get_neighbor_chunks(lookup, hit.chunk_id)
        lookup[hit.chunk_id] = replace(hit, next_chunk_id="missing")
        with self.assertRaises(KeyError):
            get_neighbor_chunks(lookup, hit.chunk_id)

    def test_middle_chunk_has_two_neighbors_even_after_an_earlier_section(self):
        doc = Document("D", "v2", "서문\n# 규정\n가나다라마바사아")
        _, chunks = build_section_index(doc, size=3)
        lookup = build_chunk_lookup(chunks)
        middle = lookup["D_v2_0002"]
        self.assertEqual(middle.prev_chunk_id, "D_v2_0001")
        self.assertEqual(middle.next_chunk_id, "D_v2_0003")
        self.assertEqual(get_neighbor_chunks(lookup, middle.chunk_id), chunks[1:4])
        with self.assertRaises(KeyError):
            get_neighbor_chunks(lookup, "unknown")
        with self.assertRaises(ValueError):
            build_chunk_lookup(chunks + chunks)

    def test_repeated_headings_and_different_versions_have_distinct_ids(self):
        text = "# 규정\n## 기한\n첫 번째.\n## 기한\n두 번째."
        doc = Document("D", "v1", text)
        sections, chunks = build_section_index(doc, size=20)
        self.assertEqual(chunks[0].heading_path, chunks[1].heading_path)
        self.assertNotEqual(chunks[0].section_id, chunks[1].section_id)
        self.assertIsNone(chunks[0].next_chunk_id)
        self.assertIsNone(chunks[1].prev_chunk_id)
        smaller, _ = build_section_index(doc, size=2)
        self.assertEqual(sections, smaller)
        for other in (Document("D", "v2", text), Document("E", "v1", text)):
            other_sections, _ = build_section_index(other, size=20)
            self.assertTrue(sections.keys().isdisjoint(other_sections))

    def test_preamble_and_headings_without_body(self):
        doc = Document("D", "v1", "서문\n# 제목\n## 비어 있는 절\n")
        sections, chunks = build_section_index(doc, size=10)
        self.assertEqual(len(sections), 1)
        self.assertEqual(sections[chunks[0].section_id].heading_path, ())
        self.assertEqual(build_section_index(Document("D", "v1", "# 제목"), size=10), ({}, []))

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
            self.assertTrue(all(c.section_id is None for c in chunks))
            self.assertTrue(all(c.prev_chunk_id is None and c.next_chunk_id is None for c in chunks))
            self.assertEqual(get_neighbor_chunks(build_chunk_lookup(chunks), chunks[1].chunk_id), [chunks[1]])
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
