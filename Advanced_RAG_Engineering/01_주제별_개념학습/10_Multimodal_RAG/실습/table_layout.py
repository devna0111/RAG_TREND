"""P1·P2의 셀 위치와 숫자 이미지 실험에서 공통으로 쓸 자료를 준비한다."""

import csv
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TablePage:
    """표 한 쪽의 제목, 단위 문장, 헤더와 본문, 각주를 원래 순서로 보관한다."""

    page_id: str
    year: int
    title: str
    units: str
    grid: tuple[tuple[str, ...], ...]
    footnote: str


def read_pages() -> list[TablePage]:
    """표자료.md의 두 페이지를 읽는다. 머리글·단위·야간 각주가 달라지면 멈춘다."""
    source = Path(__file__).resolve().parents[1] / "표자료.md"
    pages = []
    for section in source.read_text(encoding="utf-8").split("## ")[1:]:
        lines = [s.strip() for s in section.splitlines() if s.strip() and s != "---"]
        title, units, *table, footnote = lines
        match = re.match(r"(P\d+) · (\d+)년", title)
        if not match or "1회당 천 원" not in units or "22시부터 다음 날 06시 전" not in footnote:
            raise ValueError("페이지 제목과 단위, 야간 기준을 원문과 다시 대조하세요.")
        # 구분선은 주소를 가진 행이 아니므로 셀 번호를 매기기 전에 제외한다.
        rows = csv.reader([table[0], *table[2:]], delimiter="|")
        grid = tuple(tuple(v.strip() for v in row[1:-1]) for row in rows)
        if len(grid) != 3 or any(len(row) != 3 for row in grid):
            raise ValueError("3행 3열의 예제 표만 지원합니다.")
        if grid[0] != ("A · 출장 구분", "B · 주간", "C · 야간"):
            raise ValueError("머리글과 열 순서를 확인하세요.")
        if any(not v.isdecimal() for row in grid[1:] for v in row[1:]):
            raise ValueError("금액이 정수인지 확인하세요.")
        pages.append(TablePage(match[1], int(match[2]), title, units, grid, footnote))
    if len(pages) != 2 or len({p.page_id for p in pages}) != 2 or len({p.year for p in pages}) != 2:
        raise ValueError("서로 다른 두 페이지와 연도를 확인하세요.")
    return pages


def cell_boxes(page: TablePage) -> dict[str, tuple[int, int, int, int]]:
    """PDF 좌상단부터 포인트 단위로 각 셀의 (왼쪽, 위, 오른쪽, 아래)를 계산한다."""
    boxes = {}
    for row, values in enumerate(page.grid):
        for column in range(len(values)):
            left, top = 24 + 160 * column, 84 + 34 * row
            boxes[f"{chr(65 + column)}{row + 1}"] = (left, top, left + 160, top + 34)
    return boxes


# 숫자별 3×5 이진 글꼴. 각 행의 값은 세 비트를 정수로 표기했다.
GLYPHS = {
    "0": (7, 5, 5, 5, 7), "1": (2, 6, 2, 2, 7), "2": (7, 1, 7, 4, 7),
    "3": (7, 1, 7, 1, 7), "4": (5, 5, 7, 1, 1), "5": (7, 4, 7, 1, 7),
    "6": (7, 4, 7, 5, 7), "7": (7, 1, 2, 2, 2), "8": (7, 5, 7, 5, 7),
    "9": (7, 5, 7, 1, 7),
}


def draw_digits(text: str) -> tuple[str, ...]:
    """숫자 사이 한 칸을 비우고 0·1 문자열 다섯 줄로 이루어진 작은 영상을 만든다."""
    if not text or any(ch not in GLYPHS for ch in text):
        raise ValueError("0~9로 이루어진 문자열이 필요합니다.")
    return tuple("0".join(f"{GLYPHS[ch][y]:03b}" for ch in text) for y in range(5))


def bit_distance(left: tuple[str, ...], right: tuple[str, ...]) -> int:
    """같은 크기 영상에서 다른 픽셀 수를 센다. 행 또는 열 수가 다르면 실패한다."""
    return sum(a != b for row, other in zip(left, right, strict=True)
               for a, b in zip(row, other, strict=True))
