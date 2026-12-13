"""01 · 사람이 규정에서 읽어 낸 사실과 관계의 유형 규칙을 분리한다."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Fact:
    """근거가 있는 관계 하나. 원문에 붙은 조건도 함께 보존한다."""

    subject: str
    relation: str
    value: str
    doc_id: str
    condition: str = ""


SCHEMA = {
    "제출 필요": ("분실 상황", "증빙 서류"),
    "승인자": ("증빙 서류", "직책"),
    "지급 담당": ("지급 업무", "부서"),
    "신청 기한": ("정산 업무", "기간"),
}
TYPES = {
    "국내 영수증 분실": "분실 상황", "해외 영수증 분실": "분실 상황",
    "분실확인서": "증빙 서류", "현지 업체의 재발급 확인서": "증빙 서류",
    "재발급 확인서": "증빙 서류", "소속 부서장": "직책", "해외사업팀장": "직책",
    "출장비 지급": "지급 업무", "재무팀": "부서",
    "국내 출장비 정산": "정산 업무", "복귀 후 7일 이내": "기간",
}

# 6개 규정을 사람이 읽고 기록한 주석이다. 원문이 바뀌면 다시 대조한다.
FACTS = (
    Fact("국내 영수증 분실", "제출 필요", "분실확인서", "D01"),
    Fact("분실확인서", "승인자", "소속 부서장", "D02"),
    Fact("국내 출장비 정산", "신청 기한", "복귀 후 7일 이내", "D03"),
    Fact("해외 영수증 분실", "제출 필요", "현지 업체의 재발급 확인서", "D04"),
    Fact("재발급 확인서", "승인자", "해외사업팀장", "D05"),
    Fact("출장비 지급", "지급 담당", "재무팀", "D06", "승인 완료 후"),
)


def allows_relation(fact: Fact) -> bool:
    """출발점과 도착점의 유형만 검사한다. 두 직책의 사실 여부는 구분할 수 없다."""
    actual = (TYPES.get(fact.subject), TYPES.get(fact.value))
    return SCHEMA.get(fact.relation) == actual


def main() -> None:
    """승인자 후보 세 가지의 유형 검사 결과와 원문 주석의 일치 여부를 비교한다."""
    for value in ("소속 부서장", "재무팀", "해외사업팀장"):
        claim = Fact("분실확인서", "승인자", value, "D02")
        print(value, "유형 통과", allows_relation(claim), "원문 주석과 일치", claim in FACTS)


if __name__ == "__main__":
    main()
