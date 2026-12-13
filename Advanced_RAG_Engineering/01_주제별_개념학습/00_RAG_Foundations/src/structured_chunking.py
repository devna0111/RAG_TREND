"""원문 위치를 보존하면서 구분자 또는 Markdown 제목을 기준으로 문서를 나눈다."""

from collections.abc import Iterator
import re

from .step_01_load_documents import Document
from .step_02_chunk_documents import Chunk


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


def chunk_recursively(document: Document, *, size: int, use_toc: bool = False) -> list[Chunk]:
    """원문을 재귀 분할한다. use_toc=True이면 절마다 따로 나누고 제목 경로를 남긴다.

    size는 제목 보강 전 본문의 글자 수 제한이다. 1 미만이면 ValueError가 발생한다.
    """
    if size < 1:
        raise ValueError("size는 1 이상이어야 합니다.")
    sections = iter_sections(document.text) if use_toc else [(0, len(document.text), ())]
    chunks: list[Chunk] = []
    for start, end, path in sections:
        body = document.text[start:end]
        for piece in split_by_priority(body, size):
            chunks.append(Chunk(
                doc_id=document.doc_id,
                version=document.version,
                chunk_index=len(chunks),
                start=start,
                end=start + len(piece),
                text=piece,
                heading_path=path,
            ))
            start += len(piece)
    return chunks
