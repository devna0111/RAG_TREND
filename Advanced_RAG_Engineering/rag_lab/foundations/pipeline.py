"""실행 순서를 읽고 한 단계씩 바꾸는 RAG 기초 예제."""

import argparse

from .step_01_load_documents import load_documents
from .step_02_chunk_documents import chunk_documents
from .step_04_vector_search import vector_search
from .step_05_reranking import rerank
from .step_06_generation import quote_evidence


def run_pipeline(question: str, *, size: int = 80, overlap: int = 0, k: int = 2) -> str:
    """상위 2K개 조각을 재정렬해 K개까지 인용한다. K는 양수여야 한다."""
    if k < 1:
        raise ValueError("k는 1 이상이어야 합니다.")
    documents = load_documents()
    chunks = chunk_documents(documents, size=size, overlap=overlap)
    # 질문과 문서 모두 같은 규칙(step_03)으로 벡터화한다.
    matches = vector_search(question, chunks)
    candidates = [chunk for chunk, score in matches[:2 * k]]
    ranked = rerank(question, candidates)
    return quote_evidence(ranked[:k])


def main() -> None:
    """터미널에서 질문, 글자 수, 겹침, 인용 수를 바꿔 본다."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", default="분실확인서 승인자")
    parser.add_argument("--size", type=int, default=80)
    parser.add_argument("--overlap", type=int, default=0)
    parser.add_argument("-k", type=int, default=2)
    args = parser.parse_args()
    print(run_pipeline(args.question, size=args.size, overlap=args.overlap, k=args.k))


if __name__ == "__main__":
    main()
