"""학습계획에서 검색 대상인 규정 표만 읽는다."""

import re

from rag_lab import COURSE


def load_documents() -> dict[str, str]:
    """규정 ID와 원문을 반환한다. 중복 ID나 누락된 공통 규정은 오류로 알린다."""
    text = (COURSE / "학습계획.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (D\d+) \| ([^|\n]+) \|$", text, re.MULTILINE)
    documents = dict(rows)
    expected = {f"D{number:02}" for number in range(1, 7)}
    if len(documents) != len(rows) or set(documents) != expected:
        raise ValueError("학습계획의 공통 규정 D01~D06 표를 확인하세요.")
    return documents
