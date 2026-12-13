"""검색할 원문과 버전 정보를 준비한다."""

from dataclasses import dataclass, field
import re

from rag_lab import COURSE


@dataclass(frozen=True)
class Document:
    """한 버전의 원문과 문서 전체에 적용되는 정보를 보관한다.

    metadata에는 valid_from, valid_until, status 등을 넣는다.
    날짜는 YYYY-MM-DD로 적고, 종료 제한이 없으면 valid_until에 None을 쓴다.
    """

    doc_id: str
    version: str
    text: str
    metadata: dict[str, str | None] = field(default_factory=dict)


def load_documents() -> dict[str, str]:
    """규정 ID와 원문을 반환한다. 중복 ID나 누락된 공통 규정은 오류로 알린다."""
    text = (COURSE / "학습계획.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (D\d+) \| ([^|\n]+) \|$", text, re.MULTILINE)
    documents = dict(rows)
    expected = {f"D{number:02}" for number in range(1, 7)}
    if len(documents) != len(rows) or set(documents) != expected:
        raise ValueError("학습계획의 공통 규정 D01~D06 표를 확인하세요.")
    return documents
