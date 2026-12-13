"""질문과 각 조각의 코사인 유사도를 비교한다."""

from collections import Counter
from math import hypot

from .step_02_chunk_documents import Chunk
from .step_03_embedding import embed


def cosine(left: Counter[str], right: Counter[str]) -> float:
    """공통 좌표의 내적을 두 벡터 길이의 곱으로 나눈다. 빈 벡터는 0점이다."""
    denominator = hypot(*left.values()) * hypot(*right.values())
    if not denominator:
        return 0.0
    dot = sum(count * right[pair] for pair, count in left.items())
    return dot / denominator


def vector_search(question: str, chunks: list[Chunk]) -> list[tuple[Chunk, float]]:
    """겹치는 두 글자가 있는 조각을 점수순으로 반환한다. 동점은 입력순이다."""
    query = embed(question)
    matches = []
    for chunk in chunks:
        score = cosine(query, embed(chunk.embedding_text))
        if score > 0:
            matches.append((chunk, score))
    return sorted(matches, key=lambda match: match[1], reverse=True)
