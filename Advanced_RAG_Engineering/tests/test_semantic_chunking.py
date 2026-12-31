"""작은 벡터로 직접 계산한 경계와 실제 문장 ID 묶음을 대조한다."""

from copy import deepcopy
from unittest import TestCase

from rag_lab.foundations.semantic_chunking import segment_by_centroid


class CentroidChunkingTests(TestCase):
    def test_compare_before_adding_and_restart_at_the_boundary(self):
        # B와 C의 유사도는 0.707이지만, A와 B의 중심과 C의 유사도는 0.447이다.
        # C로 새 청크를 시작해야 D가 C와 같은 청크에 들어간다.
        vectors = {"A": [1, 0], "B": [1, 1], "C": [0, 1], "D": [-1, 1]}
        original = deepcopy(vectors)
        groups = segment_by_centroid(["A", "B", "C", "D"], vectors, threshold=0.5)
        self.assertEqual(groups, [["A", "B"], ["C", "D"]])
        self.assertEqual(vectors, original)

    def test_centroid_includes_every_accepted_sentence_in_input_order(self):
        # A 두 개만 보면 C와 직교하지만, B까지 반영한 누적합 [3, 1]로는 0.316이다.
        vectors = {"C": [0, 1], "B": [1, 1], "A": [1, 0]}
        ids = ["A", "A", "B", "C"]
        self.assertEqual(segment_by_centroid(ids, vectors, 0.3), [ids])
        self.assertEqual(segment_by_centroid(ids, vectors, 0.4), [["A", "A", "B"], ["C"]])

    def test_equal_score_stays_in_the_chunk(self):
        vectors = {"A": [1, 0], "B": [0, 1]}
        self.assertEqual(segment_by_centroid(["A", "B"], vectors, 0), [["A", "B"]])

    def test_empty_and_single_sentence(self):
        self.assertEqual(segment_by_centroid([], {}, 0.5), [])
        self.assertEqual(segment_by_centroid(["A"], {"A": [1, 0]}, 0.5), [["A"]])

    def test_invalid_vectors_do_not_silently_create_boundaries(self):
        for vectors in (
            {"A": [0, 0]},
            {"A": [1, 0], "B": [1]},
            {"A": [1, 0], "B": [float("nan"), 0]},
            # 정반대 벡터가 합쳐지면 중심이 영벡터라 C와 비교할 수 없다.
            {"A": [1, 0], "B": [-1, 0], "C": [0, 1]},
        ):
            with self.subTest(vectors=vectors), self.assertRaises(ValueError):
                segment_by_centroid(list(vectors), vectors, -1)

    def test_threshold_must_be_a_cosine_score(self):
        for threshold in (-1.1, 1.1, float("nan")):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                segment_by_centroid(["A"], {"A": [1, 0]}, threshold)
