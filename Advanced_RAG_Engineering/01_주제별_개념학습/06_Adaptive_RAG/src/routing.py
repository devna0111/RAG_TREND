"""06 · 질문 본문의 단서로 첫 경로와 확인할 사실을 고른다."""

# 05의 개발 실험에서 고정한 검색 방식이다. 평가할 때 다시 학습하지 않는다.
BASELINE = "vector"


def mentions(text: str, words: tuple[str, ...]) -> bool:
    """제한된 어휘에서 하나 이상의 표현이 보이는지 확인한다."""
    return any(word in text for word in words)


def choose_route(question: str) -> str:
    """서식 전용, 비교, 관계 탐색, 기본 검색 순으로 분기한다."""
    if mentions(question, ("목록으로 정리", "서식만 변경")) and not mentions(
        question, ("규정", "승인", "한도", "기한", "지급")
    ):
        return "format"
    if mentions(question, ("국내외", "비교", "공통점", "차이점")):
        return "global"
    if mentions(question, ("승인", "결재", "직책")):
        return "local"
    return BASELINE


def requested_fields(question: str) -> list[tuple[str, str]]:
    """출장 규정의 제한된 어휘로 (대상, 요구 관계)를 만든다. 모르는 항목은 남긴다."""
    fields = []
    regions = [name for name in ("국내", "해외") if name in question]
    if "국내외" in question:
        regions = ["국내", "해외"]

    forms = [name for name in ("분실확인서", "재발급 확인서") if name in question]
    procedure = "절차" in question
    approval = procedure or mentions(question, ("승인", "결재", "직책"))
    lost_receipt = mentions(question, ("분실", "잃어", "사라", "없을"))
    if approval and forms:
        for form in forms:
            fields.append((form, "승인자"))
    for region in regions:
        incident = f"{region} 영수증 분실"
        if lost_receipt and (procedure or "서류" in question or (approval and not forms)):
            fields.append((incident, "제출 필요"))
        if lost_receipt and approval and not forms:
            fields.append((incident, "승인자"))
        if mentions(question, ("기한", "언제까지", "며칠")):
            fields.append((f"{region} 출장비 정산", "신청 기한"))
    if procedure or "지급" in question:
        fields.append(("출장비 지급", "지급 담당"))
    if "한도" in question:
        fields.append(("출장비", "한도"))
    return fields or [("미지정", "확인 필요")]


def main() -> None:
    """개발 질문별로 첫 검색 경로와 답변에 필요한 관계를 출력한다."""
    from rag_lab.evaluation import development_cases

    for case in development_cases():
        print(case.case_id, choose_route(case.question), requested_fields(case.question))


if __name__ == "__main__":
    main()
