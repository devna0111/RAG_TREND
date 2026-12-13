"""03 · 단어 빈도, 문자 벡터, 순위 결합을 같은 원문에 적용한다."""

import re
from collections import Counter
from math import log
from statistics import mean

from rag_lab.foundations.step_01_load_documents import load_documents
from rag_lab.foundations.step_02_chunk_documents import Chunk
from rag_lab.foundations.step_04_vector_search import vector_search
from rag_lab.foundations.step_05_reranking import rerank


def tokenize(text: str) -> list[str]:
    """문장 부호를 없애고 조사 일부만 제거한다. 한국어 형태소 분석의 한계를 실험한다."""
    words = re.findall(r"\w+", text.lower())
    return [re.sub(r"(?<=\w\w)[은는이가을를와과의]$", "", word) for word in words]


def bm25(question: str, documents: dict[str, str], *, k1=1.2, b=0.75) -> list[str]:
    """단어 빈도와 길이로 문서를 채점해 양의 점수를 받은 원문 ID를 반환한다."""
    counts = {doc: Counter(tokenize(text)) for doc, text in documents.items()}
    avg_length = mean([terms.total() for terms in counts.values()] or [0])
    if not avg_length:
        return []
    scores = Counter()
    for word in sorted(set(tokenize(question))):
        frequency = sum(word in terms for terms in counts.values())
        idf = log(1 + (len(counts) - frequency + 0.5) / (frequency + 0.5))
        for doc, terms in counts.items():
            tf = terms[word]
            if tf:
                norm = 1 - b + b * terms.total() / avg_length
                scores[doc] += idf * tf * (k1 + 1) / (tf + k1 * norm)
    return [doc for doc, score in scores.most_common()]


def fuse_rankings(rankings: list[list[str]], *, constant: int = 60) -> list[str]:
    """검색기별 중복 ID를 제거한 뒤 1위부터 역순위 점수를 더한다."""
    if constant < 0:
        raise ValueError("상수는 0 이상이어야 합니다.")
    scores = Counter()
    for ranking in rankings:
        for rank, doc in enumerate(dict.fromkeys(ranking), start=1):
            scores[doc] += 1 / (constant + rank)
    return [doc for doc, score in scores.most_common()]


def retrieve(question: str, method: str, documents: dict[str, str]) -> list[str]:
    """문서 하나를 한 조각으로 두고 검색기마다 후보를 5개까지 뽑는다."""
    if method not in ("bm25", "vector", "rrf", "rerank"):
        raise ValueError(f"알 수 없는 검색 방식 {method}")
    if method == "bm25":
        return bm25(question, documents)[:5]

    chunks = {doc: Chunk(doc, 0, len(text), text) for doc, text in documents.items()}
    vector = [chunk.doc_id for chunk, score in vector_search(question, list(chunks.values()))[:5]]
    if method == "vector":
        return vector
    lexical = bm25(question, documents)[:5]
    fused = fuse_rankings([lexical, vector])[:5]
    if method == "rrf":
        return fused
    return [chunk.doc_id for chunk in rerank(question, [chunks[doc] for doc in fused])]


def main() -> None:
    """한 질문에 네 가지 검색 방식을 적용하고 원문 ID 순위를 출력한다."""
    docs = load_documents()
    for method in ("bm25", "vector", "rrf", "rerank"):
        print(method, retrieve("분실확인서 승인자", method, docs))


if __name__ == "__main__":
    main()
