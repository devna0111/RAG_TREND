"""후보를 다시 읽고 질문의 긴 단어와 일치하는지 확인한다."""

import re

from .step_02_chunk_documents import Chunk


def rerank(question: str, candidates: list[Chunk]) -> list[Chunk]:
    """두 글자 이상인 질문 단어를 많이 포함한 조각부터 둔다. 동점은 기존 순위다."""
    terms = set(re.findall(r"\w{2,}", question))

    def count_matches(chunk: Chunk) -> int:
        return sum(term in chunk.text for term in terms)

    return sorted(candidates, key=count_matches, reverse=True)
