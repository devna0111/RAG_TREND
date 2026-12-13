"""첫 실습에서 검색 대상과 원문 위치를 확인한다."""

from .step_01_load_documents import load_documents
from .step_02_chunk_documents import chunk_documents


def main() -> None:
    """공통 규정과 청크를 출력하고 한 행이 온전히 보존되지 않으면 오류를 알린다."""
    documents = load_documents()
    print(f"원문 {len(documents)}건")
    for doc_id, text in documents.items():
        print(doc_id, text)

    # 기본 파이프라인의 80자 제한 안에 각 규정이 들어가는지 확인한다.
    chunks = chunk_documents(documents, size=80, overlap=0)
    print(f"\n검색할 청크 {len(chunks)}개")
    if len(chunks) != len(documents):
        raise ValueError("첫 실습에서는 규정 한 행이 청크 하나가 되어야 합니다.")

    for doc_id, chunk in zip(documents, chunks):
        print(chunk)
        original = documents[doc_id]
        if chunk.doc_id != doc_id or chunk.text != original:
            raise ValueError(f"{doc_id}의 청크와 원문을 대조하세요.")
        # Python에서 끝 위치는 포함하지 않는다. [0:20]은 처음 20글자다.
        if chunk.start != 0 or chunk.end != len(original):
            raise ValueError(f"{doc_id}의 시작 위치와 끝 위치를 확인하세요.")


if __name__ == "__main__":
    main()
