"""출장 규정 별책 한 권을 나누고 청크별로 원문 위치를 확인한다."""

from . import CHAPTER
from .step_01_load_documents import Document
from .step_02_chunk_documents import chunk_document


def load_manual() -> Document:
    """공통 비교용 별책을 UTF-8로 읽는다. 파일을 읽지 못하면 오류를 그대로 알린다."""
    path = CHAPTER / "실습" / "datasets" / "manual.txt"
    return Document(
        doc_id="MANUAL",
        version="v1",
        text=path.read_text(encoding="utf-8"),
        # 별책에는 실제 시행일이 없으므로 확인 가능한 파일명만 기록한다.
        metadata={"source": path.name},
    )


def main() -> None:
    """별책의 원문과 고정 크기 분할 결과를 출력한다."""
    document = load_manual()
    print(f"{document.metadata['source']} 원문 {len(document.text)}자")
    print(document.text)

    chunks = chunk_document(document, size=64, overlap=18)
    print(f"분할 결과 {len(chunks)}개")
    for chunk in chunks:
        print(f"\n{chunk.chunk_id} [{chunk.start}:{chunk.end}] {len(chunk.text)}자")
        print(chunk.text)


if __name__ == "__main__":
    main()
