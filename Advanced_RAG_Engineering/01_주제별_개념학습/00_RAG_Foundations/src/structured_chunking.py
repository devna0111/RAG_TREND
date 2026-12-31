"""원문 위치를 보존하면서 구분자 또는 Markdown 제목을 기준으로 문서를 나눈다."""

from collections.abc import Iterator
import re
from urllib.parse import quote

from .step_01_load_documents import Document
from .step_02_chunk_documents import Chunk, Section, make_chunk_id


def split_by_priority(
    text: str,
    limit: int,
    separators: tuple[str, ...] = ("\n\n", "\n", ". ", "? ", "! ", " "),
) -> list[str]:
    """긴 부분만 다음 구분자로 나눈다. 양수인 limit은 공백을 포함한 최대 글자 수다.

    결과를 순서대로 이어 붙이면 원문이 된다. 빈 입력은 빈 목록을 반환한다.
    """
    if limit < 1:
        raise ValueError("limit은 1 이상이어야 합니다.")
    if len(text) <= limit:
        return [text] if text else []
    if not separators:
        return [text[i:i + limit] for i in range(0, len(text), limit)]

    separator = separators[0]
    parts = text.split(separator)
    chunks: list[str] = []
    for index, part in enumerate(parts):
        # 사라진 구분자를 앞 조각에 돌려놓아 원문 위치가 밀리지 않도록 한다.
        if index < len(parts) - 1:
            part += separator
        for piece in split_by_priority(part, limit, separators[1:]):
            if chunks and len(chunks[-1]) + len(piece) <= limit:
                chunks[-1] += piece
            else:
                chunks.append(piece)
    return chunks


def iter_sections(text: str) -> Iterator[tuple[int, int, tuple[str, ...]]]:
    """별책의 #~###### 제목을 읽어 본문 시작, 끝, 상위 제목 경로를 차례로 돌려준다.

    첫 제목 앞의 본문은 빈 경로를 쓴다. 제목만 있고 본문이 없는 절은 건너뛴다.
    코드 블록 등 복잡한 Markdown 문법은 처리하지 않는다.
    """
    headings: list[tuple[int, str]] = []
    start = 0
    path: tuple[str, ...] = ()
    for match in re.finditer(r"^(#{1,6})[ \t]+(.+)(?:\n|$)", text, re.MULTILINE):
        if text[start:match.start()].strip():
            yield start, match.start(), path

        level = len(match.group(1))
        # 같은 깊이의 다음 절로 넘어가면 직전 절과 그 아래 제목을 모두 지운다.
        while headings and headings[-1][0] >= level:
            headings.pop()
        headings.append((level, match.group(2).strip()))
        path = tuple(title for _, title in headings)
        start = match.end()

    if text[start:].strip():
        yield start, len(text), path


def build_section_index(
    document: Document, *, size: int, use_toc: bool = True
) -> tuple[dict[str, Section], list[Chunk]]:
    """문서를 한 번 훑어 부모 절을 ID로 찾는 사전과 원문 순서의 청크 목록을 만든다.

    size는 제목을 붙이기 전 본문의 최대 글자 수다. 1 미만이면 ValueError가 발생한다.
    절마다 분할을 마친 뒤 같은 절의 앞뒤 청크만 연결한다.
    use_toc=False이면 청크가 여러 절에 걸칠 수 있어 부모 사전과 이웃 연결을 비워 둔다.
    """
    if size < 1:
        raise ValueError("size는 1 이상이어야 합니다.")
    sections_by_id: dict[str, Section] = {}
    chunks: list[Chunk] = []
    ranges = iter_sections(document.text) if use_toc else [(0, len(document.text), ())]
    for number, (start, end, path) in enumerate(ranges):
        body = document.text[start:end]
        pieces = split_by_priority(body, size)
        first_index = len(chunks)
        section_id = None
        section_chunk_ids = []
        if use_toc:
            # 같은 제목이 반복돼도 순번은 다르다. ID 안의 콜론은 구분자와 구별한다.
            section_id = f"{quote(document.doc_id)}:{quote(document.version)}:S{number:04d}"
            sections_by_id[section_id] = Section(
                section_id=section_id,
                doc_id=document.doc_id,
                version=document.version,
                heading_path=path,
                start=start,
                end=end,
                text=body,
            )
            # 문서 전체의 순번으로 ID를 만들되, 이웃을 찾는 목록은 절마다 새로 만든다.
            section_chunk_ids = [
                make_chunk_id(document.doc_id, document.version, first_index + offset)
                for offset in range(len(pieces))
            ]

        for offset, piece in enumerate(pieces):
            prev_id = None
            next_id = None
            if section_id is not None:
                # 첫 조각에서 [-1]을 읽으면 마지막 조각으로 되돌아가므로 경계를 확인한다.
                if offset > 0:
                    prev_id = section_chunk_ids[offset - 1]
                if offset + 1 < len(section_chunk_ids):
                    next_id = section_chunk_ids[offset + 1]

            chunks.append(Chunk(
                doc_id=document.doc_id,
                version=document.version,
                chunk_index=first_index + offset,
                start=start,
                end=start + len(piece),
                text=piece,
                heading_path=path,
                section_id=section_id,
                prev_chunk_id=prev_id,
                next_chunk_id=next_id,
            ))
            start += len(piece)
    return sections_by_id, chunks


def build_chunk_lookup(chunks: list[Chunk]) -> dict[str, Chunk]:
    """검색 전에 한 번만 청크 ID별 사전을 만든다. 중복 ID는 덮어쓰지 않고 ValueError로 알린다."""
    chunks_by_id = {}
    for chunk in chunks:
        chunk_id = chunk.chunk_id
        if chunk_id in chunks_by_id:
            raise ValueError(f"청크 ID가 중복됩니다. 분할 설정과 문서 버전을 확인하세요. {chunk_id}")
        chunks_by_id[chunk_id] = chunk
    return chunks_by_id


def get_neighbor_chunks(chunks_by_id: dict[str, Chunk], chunk_id: str) -> list[Chunk]:
    """검색된 청크와 같은 절에서 앞뒤 한 개씩을 원문 순서로 가져온다.

    검색 ID나 연결된 ID가 사전에 없으면 KeyError가 발생한다.
    다른 절로 연결된 경우 ValueError로 알려 잘못된 문맥이 섞이는 것을 막는다.
    """
    hit = chunks_by_id[chunk_id]
    if hit.section_id is None:
        return [hit]

    window = []
    for key in (hit.prev_chunk_id, chunk_id, hit.next_chunk_id):
        if key is None:
            continue
        chunk = chunks_by_id[key]
        if chunk.section_id != hit.section_id:
            raise ValueError(f"다른 절의 청크가 연결됐습니다. {chunk_id} → {key}")
        window.append(chunk)
    return window


def chunk_recursively(document: Document, *, size: int, use_toc: bool = False) -> list[Chunk]:
    """원문을 재귀 분할해 청크만 반환한다. 부모 사전도 필요하면 build_section_index를 쓴다.

    use_toc=True이면 절마다 따로 나눈다. 최대 글자 수 size가 1 미만이면 ValueError가 발생한다.
    """
    _, chunks = build_section_index(document, size=size, use_toc=use_toc)
    return chunks
