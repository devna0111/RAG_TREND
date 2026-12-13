"""선택 응용 · 출장정산 JSON에서 한 건의 변경을 검토하고 메모리 사본에 적용한다."""

import json
from copy import deepcopy
from dataclasses import dataclass

from rag_lab import PROJECTS
from rag_lab.correction import inspect_evidence
from rag_lab.integrated import run_variant


@dataclass(frozen=True)
class Proposal:
    """검토 시점의 행 번호, 원래 값과 E~G열에 제안할 세 값."""

    row: int
    before: tuple
    after: tuple[str, str, str]


def load_workbook() -> dict:
    """실습서 09의 원본 스냅샷을 메모리로 읽는다."""
    path = PROJECTS / "09주차_Univer_아키텍처와_문서_모델" / "출장정산.json"
    return json.loads(path.read_text(encoding="utf-8"))


def find_row(workbook: dict, claim_id: str) -> int:
    """A열의 고유한 건 ID를 찾아 화면의 1부터 세는 행 번호로 바꾼다."""
    rows = workbook["sheets"]["claims"]["cellData"]
    matches = [int(key) + 1 for key, row in rows.items() if row.get("0", {}).get("v") == claim_id]
    if len(matches) != 1:
        raise ValueError("건 ID가 없거나 중복되었습니다.")
    return matches[0]


def propose_edit(workbook: dict, claim_id: str) -> Proposal:
    """영수증 분실 건의 서류와 승인자를 검색한다. 근거가 부족하면 제안을 중지한다."""
    number = find_row(workbook, claim_id)
    row = workbook["sheets"]["claims"]["cellData"][str(number - 1)]
    before = tuple(row.get(str(i), {}).get("v") for i in range(7))
    if before[2] != "분실" or any(col in row for col in ("4", "5", "6")):
        raise ValueError("영수증 분실 건의 비어 있는 E~G열만 연습합니다.")
    question = f"{before[1]} 출장 영수증 분실 시 필요 서류와 승인자는?"
    result = run_variant(question, "D")
    sources = [doc for claim in result["claims"] for doc in claim["source_ids"]]
    facts, missing = inspect_evidence(question, sources)
    if missing or len(facts) != 2:
        raise ValueError("두 칸을 채울 근거가 부족합니다.")
    form, approver = facts
    return Proposal(number, before, (form.value, approver.value, ",".join(sources)))


def preview_edit(workbook: dict, proposal: Proposal, *, approved: bool) -> dict:
    """승인과 재조회 결과가 일치할 때만 복사본에 쓴다. 파일은 저장하지 않는다."""
    copy = deepcopy(workbook)
    if not approved:
        return copy
    if propose_edit(workbook, proposal.before[0]) != proposal:
        raise ValueError("행, 기존 값 또는 제안이 달라졌습니다. 다시 검토하세요.")
    row = copy["sheets"]["claims"]["cellData"][str(proposal.row - 1)]
    for column, value in zip(("4", "5", "6"), proposal.after, strict=True):
        row[column] = {"v": value}
    return copy


if __name__ == "__main__":
    book = load_workbook()
    for key in ("C-01", "C-02"):
        proposal = propose_edit(book, key)
        print(key, proposal)
        preview = preview_edit(book, proposal, approved=True)
        print("사본에서 보존한 수식", preview["sheets"]["claims"]["cellData"]["3"]["3"]["f"])
