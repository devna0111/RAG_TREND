"""검색 조각에도 인용할 원문 위치를 남긴다."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    """원문에서 [start:end]로 복원할 수 있는 한 조각."""

    doc_id: str
    start: int
    end: int
    text: str


def chunk_documents(documents: dict[str, str], *, size: int, overlap: int) -> list[Chunk]:
    """글자 수로 자른다. 겹침은 0 이상이며 크기보다 작아야 한다."""
    if not 0 <= overlap < size:
        raise ValueError("0 <= overlap < size 조건을 확인하세요.")
    chunks = []
    for doc_id, text in documents.items():
        start = 0
        while start < len(text):
            end = min(start + size, len(text))
            chunks.append(Chunk(doc_id, start, end, text[start:end]))
            if end == len(text):
                break
            start = end - overlap
    return chunks
