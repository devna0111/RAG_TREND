"""02주차 · 개발 문항의 근거를 1주차 관계표와 대조하고 빈 채점표를 만든다."""

from rag_lab.evaluation import Case, development_cases


def prepare_cases(cases: list[Case], source: dict) -> list[dict]:
    """원문과 관계표 양쪽에서 근거를 찾고, 질문 순서와 필수 묶음을 보존한다.

    질문이 비어 있거나 ID가 겹치면 ValueError를 낸다. 빈 외부 목록은 보류
    평가에 사용한다. 내부에 빈 묶음이 있거나 근거가 누락되면 진행을 중단한다.
    """
    documents = source["documents"]
    annotated = {fact["doc_id"] for fact in source["facts"]}
    available = annotated.intersection(documents)
    seen = set()
    prepared = []
    for case in cases:
        if not case.case_id or case.case_id in seen or not case.question.strip():
            raise ValueError(f"{case.case_id}의 질문과 ID 중복 여부를 확인하세요.")
        if any(case.question in text for text in documents.values()):
            raise ValueError(f"{case.case_id} 질문이 검색 원문에 들어갔습니다.")
        if case.k < 1 or any(not group for group in case.groups):
            raise ValueError(f"{case.case_id}의 K와 필수 근거 묶음을 확인하세요.")
        for group in case.groups:
            missing = group - available
            if missing:
                raise ValueError(f"{case.case_id}의 근거 {sorted(missing)}를 원문과 관계표에서 확인하세요.")
        seen.add(case.case_id)
        prepared.append({
            "case_id": case.case_id,
            "question": case.question,
            "k": case.k,
            "groups": [sorted(group) for group in case.groups],
        })
    if not any(case["groups"] for case in prepared):
        raise ValueError("검색을 비교할 근거가 있는 개발 질문이 필요합니다.")
    return prepared


def blank_scorecard(cases: list[dict]) -> dict:
    """문항 ID별 미채점 칸을 만든다. 보류 문항은 검색 평균에서 제외한다."""
    card = {}
    for case in cases:
        if case["groups"]:
            row = dict.fromkeys(("recall", "precision", "f1", "group_rr", "below_k", "absent"))
        else:
            row = {"abstention_correct": None}
        card[case["case_id"]] = row
    return card


def run(history: dict[int, dict]) -> dict:
    """1주차 자료로 개발 문항을 검증하고 3주차에 넘길 질문·채점 기준을 반환한다."""
    cases = prepare_cases(development_cases(), history[1])
    return {
        "cases": cases,
        "metrics": {
            "recall": "상위 K에서 하나라도 적중한 필수 묶음 수 / 전체 필수 묶음 수",
            "precision": "상위 K의 서로 다른 관련 문서 수 / K",
            "f1": "재현율과 정밀도의 조화평균. 둘 다 0이면 0",
            "group_rr": "묶음별 첫 적중 순위 역수의 평균. 상위 K에서 빠진 묶음은 0",
            "below_k": "후보에는 있지만 상위 K에 없는 필수 묶음",
            "absent": "후보 어디에도 없는 필수 묶음",
            "abstention_correct": "근거 없는 질문에서 실제 답변 상태가 abstained이면 참",
        },
        "scorecard": blank_scorecard(cases),
    }
