"""10 · 마크다운 표에서 페이지, 셀, 단위와 각주를 함께 읽는다."""

import re
from dataclasses import dataclass
from datetime import time

from rag_lab import CONCEPTS


@dataclass(frozen=True)
class Limit:
    """셀에 적힌 천 원 단위 값과 해당 위치."""

    page: str
    cell: str
    thousands: int

    @property
    def won(self) -> int:
        """1회당 한도를 원 단위로 환산한다."""
        return self.thousands * 1000


def is_night(boarding: time) -> bool:
    """현지 탑승 시각이 22시부터 다음 날 06시 전까지인지 확인한다."""
    return boarding >= time(22) or boarding < time(6)


def lookup_limit(year: int, region: str, boarding: time, *, period="1회") -> Limit | None:
    """표에서 연도와 지역에 맞는 셀을 찾는다. 없는 기간·지역·연도는 보류한다."""
    if period != "1회":
        return None
    path = CONCEPTS / "10_Multimodal_RAG" / "표자료.md"
    pages = path.read_text(encoding="utf-8").split("## ")[1:]
    for page in pages:
        title = re.match(r"(P\d+) · (\d+)년", page)
        if not title or int(title[2]) != year:
            continue
        if "1회당 천 원" not in page or "22시부터 다음 날 06시 전" not in page:
            raise ValueError("표의 단위 또는 각주가 바뀌었습니다.")
        rows = [line for line in page.splitlines() if line.startswith("|")]
        if "B · 주간 | C · 야간" not in rows[0]:
            raise ValueError("주간·야간 열 순서를 확인하세요.")
        for number, line in enumerate(rows[2:], start=2):
            label, day, night = [cell.strip() for cell in line.strip("|").split("|")]
            if region == label:
                column, value = ("C", night) if is_night(boarding) else ("B", day)
                return Limit(title[1], f"{column}{number}", int(value))
    return None


def main() -> None:
    """연도와 탑승 시각에 따른 한도, 셀 주소와 전년 차이를 출력한다."""
    current = lookup_limit(2026, "국내", time(22))
    overseas = lookup_limit(2025, "해외", time(6))
    previous = lookup_limit(2025, "국내", time(22))
    for result in (current, overseas):
        print(result.page, result.cell, f"{result.won:,}원")
    print("전년 대비", f"{current.won - previous.won:,}원")
    print("누적 한도", lookup_limit(2026, "국내", time(22), period="하루"))


if __name__ == "__main__":
    main()
