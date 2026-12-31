"""검색 조각에도 인용할 원문 위치를 남긴다."""

from dataclasses import dataclass

from .step_01_load_documents import Document


@dataclass(frozen=True)
class Section:
    """한 문서 버전에서 제목 아래의 본문 범위를 나타낸다.

    text에 본문을 저장해 부모 절만 조회해도 읽을 수 있다. 원문 대조용 위치도 남긴다.
    start는 첫 글자의 위치이고 end는 마지막 글자 바로 다음 위치다.
    """

    section_id: str
    doc_id: str
    version: str
    heading_path: tuple[str, ...]
    start: int
    end: int
    text: str


def make_chunk_id(doc_id: str, version: str, chunk_index: int) -> str:
    """문서 ID, 버전, 문서 안에서 0부터 세는 순번을 한 ID로 묶는다."""
    return f"{doc_id}_{version}_{chunk_index:04d}"


@dataclass(frozen=True)
class Chunk:
    """원문 한 조각과 부모 절, 같은 절에 있는 앞뒤 조각의 ID를 기록한다.

    해당 방향에 이웃이 없으면 None이다. 절을 구분하지 않은 경우에는 세 ID 모두 None이다.
    """

    doc_id: str
    start: int
    end: int
    text: str
    version: str = "v1"
    chunk_index: int = 0
    heading_path: tuple[str, ...] = ()
    section_id: str | None = None
    prev_chunk_id: str | None = None
    next_chunk_id: str | None = None

    @property
    def embedding_text(self) -> str:
        """검색용 본문 앞에 제목 경로를 붙인다. 인용할 원문 text는 그대로 둔다."""
        if not self.heading_path:
            return self.text
        return " > ".join(self.heading_path) + "\n" + self.text

    @property
    def chunk_id(self) -> str:
        """문서 ID, 버전, 0부터 시작하는 순번으로 식별자를 만든다."""
        return make_chunk_id(self.doc_id, self.version, self.chunk_index)


def _validate_chunk_size(size: int, overlap: int) -> None:
    if not 0 <= overlap < size:
        raise ValueError("0 <= overlap < size 조건을 확인하세요.")


def chunk_document(document: Document, *, size: int, overlap: int) -> list[Chunk]:
    """한 문서를 최대 size글자씩 나눠 원문 순서대로 반환한다.

    이웃한 조각은 overlap글자만큼 겹친다. 빈 원문은 빈 목록을 반환한다.
    겹침이 음수이거나 크기 이상이면 다음 조각을 만들 수 없어 ValueError가 발생한다.
    """
    _validate_chunk_size(size, overlap)
    chunks: list[Chunk] = []
    step = size - overlap
    for index, start in enumerate(range(0, len(document.text), step)):
        end = min(start + size, len(document.text))
        chunks.append(Chunk(
            doc_id=document.doc_id,
            version=document.version,
            chunk_index=index,
            start=start,
            end=end,
            text=document.text[start:end],
        ))
        # 원문 끝에 닿으면 겹치는 글자만으로 된 조각을 다시 만들지 않는다.
        if end == len(document.text):
            break
    return chunks


def chunk_documents(documents: dict[str, str], *, size: int, overlap: int) -> list[Chunk]:
    """기존 실습의 ID와 원문 사전을 첫 버전(v1)으로 읽고 문서별로 나눈다."""
    _validate_chunk_size(size, overlap)
    chunks = []
    for doc_id, text in documents.items():
        document = Document(doc_id=doc_id, version="v1", text=text)
        chunks.extend(chunk_document(document, size=size, overlap=overlap))
    return chunks
