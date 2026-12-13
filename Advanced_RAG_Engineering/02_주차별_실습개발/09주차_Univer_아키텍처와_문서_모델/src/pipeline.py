"""9주차 · 선택한 답변과 검증한 규정을 정산표의 건 ID에 연결한다."""

from copy import deepcopy

from rag_lab.workbook import find_row, load_workbook

# 모의 편집 요청에서 정한 대상이다. 검색 순위나 청구액으로 업무 대상을 추측하지 않는다.
REQUESTS = {
    "Q02": {"claim_id": "C-01", "region": "국내", "columns": "EFG"},
    "Q03": {"claim_id": "C-02", "region": "해외", "columns": "EFG"},
    "Q05": {"claim_id": "C-01", "region": "국내", "columns": "D"},
}
HEADERS = ["건 ID", "출장 구분", "영수증", "청구액(원)", "제출서류", "승인자", "근거 ID"]


def read_claim(workbook: dict, claim_id: str) -> dict:
    """문서와 열 제목을 확인하고 고유한 건의 화면 행 번호와 A~D 값을 돌려준다.

    이름이나 탭 순서는 바뀌어도 된다. 다른 양식, 건 누락·중복, 수식으로 만든
    입력값은 이 실습에서 안전하게 읽을 수 없으므로 ValueError로 중단한다.
    """
    sheet = workbook.get("sheets", {}).get("claims", {})
    if workbook.get("id") != "travel-demo" or sheet.get("id") != "claims":
        raise ValueError("정산표 문서 ID와 시트 ID를 확인하세요.")
    rows = sheet["cellData"]
    header = rows.get("0", {})
    if [header.get(str(i), {}).get("v") for i in range(7)] != HEADERS:
        raise ValueError("정산표의 A~G 열 제목 또는 순서가 달라졌습니다.")

    number = find_row(workbook, claim_id)
    row = rows[str(number - 1)]
    inputs = [row.get(str(i), {}) for i in range(4)]
    if any("f" in cell or cell.get("v") is None for cell in inputs):
        raise ValueError("A~D열에는 건 정보와 청구액 원본이 필요합니다.")
    return {
        "claim_id": claim_id,
        "row": number,
        "region": inputs[1]["v"],
        "receipt": inputs[2]["v"],
        "amount_won": inputs[3]["v"],
    }


def match_citations(citations: list[dict], documents: dict, validated: list[dict]) -> dict:
    """원문과 정확히 일치하는 인용을 6주차 사실에 연결하고 누락과 불일치를 남긴다.

    이 자료에서 인용은 문장 전체다. 같은 문서를 여러 번 인용해도 사실은 한 번만 쓴다.
    제출·승인에 실제로 쓸 수 있는지는 11주차에 업무 조건과 함께 판단한다.
    """
    accepted, issues = [], []
    for citation in citations:
        doc_id = citation["doc_id"]
        if doc_id not in documents or documents[doc_id] != citation["text"]:
            issues.append({"doc_id": doc_id, "reason": "source_mismatch"})
            continue
        matches = [fact for fact in validated if fact["doc_id"] == doc_id]
        if not matches:
            issues.append({"doc_id": doc_id, "reason": "not_validated"})
        for fact in matches:
            if fact["value"] not in citation["text"] or fact["condition"] not in citation["text"]:
                issues.append({"doc_id": doc_id, "reason": "fact_mismatch"})
            elif fact not in accepted:
                accepted.append(deepcopy(fact))
    return {"facts": accepted, "issues": issues}


def link_requests(history: dict[int, dict], workbook: dict) -> dict:
    """8주차 답변의 상태와 근거를 유지한 채 각 요청에 현재 정산 건을 연결한다."""
    requests = {}
    for question_id, target in REQUESTS.items():
        answer = history[8]["answers"][question_id]
        claim = read_claim(workbook, target["claim_id"])
        if claim["region"] != target["region"]:
            raise ValueError(f"{question_id}와 정산 건의 출장 구분이 다릅니다.")
        evidence = match_citations(
            answer["citations"], history[1]["documents"], history[6]["validated"]
        )
        requests[question_id] = {
            "claim": claim,
            "columns": target["columns"],
            "status": answer["status"],
            "citations": deepcopy(answer["citations"]),
            **evidence,
        }
    return requests


def run(history: dict[int, dict]) -> dict:
    """초기 정산표와 세 요청의 연결 결과를 반환한다. 파일과 이전 답변은 수정하지 않는다."""
    workbook = load_workbook()
    requests = link_requests(history, workbook)
    return {"selected": history[8]["selected"], "workbook": workbook, "requests": requests}
