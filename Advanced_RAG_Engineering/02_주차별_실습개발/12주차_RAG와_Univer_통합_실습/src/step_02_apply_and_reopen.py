"""승인이 확인된 변경만 사본에 쓰고 JSON을 다시 열어 보존 범위를 검사한다."""

from copy import deepcopy
import json

from rag_lab.weekly import load_pipeline
from rag_lab.workbook import find_row

from .step_01_check_approval import workbook_digest


def verify_reopened(original: dict, reopened: dict, proposals: list[dict]) -> dict:
    """승인한 셀의 실제 값과 나머지 문서 전체를 비교한다. 하나라도 다르면 ValueError다.

    새로 생긴 E~G 셀을 검증 후 검사용 사본에서 제거하면 초기 정산표가 그대로 남아야 한다.
    """
    cells = load_pipeline(10)
    total = cells.check_total(reopened)
    if total != cells.check_total(original):
        raise ValueError("두 청구액, 합계 또는 수식이 바뀌었습니다.")
    remainder = deepcopy(reopened)
    changed = []
    for proposal in proposals:
        claim_id = proposal["claim"]["claim_id"]
        number = find_row(original, claim_id)
        before = cells.inspect_target(original, claim_id, "EFG")
        if before["occupied"] or proposal["range"] != before["range"]:
            raise ValueError("검토한 빈칸과 실제 대상이 다릅니다.")
        after = cells.inspect_target(reopened, claim_id, "EFG")
        if after["range"] != before["range"] or after["before"] != proposal["after"]:
            raise ValueError("다시 연 행이나 셀 값이 제안과 다릅니다.")
        row = remainder["sheets"]["claims"]["cellData"][str(number - 1)]
        for column, value in zip("EFG", proposal["after"][0], strict=True):
            address = f"{column}{number}"
            _, key = cells.cell_keys(remainder["sheets"]["claims"], address)
            if row.pop(key, None) != {"v": value}:
                raise ValueError(f"{address}가 중복되었거나 다른 속성이 추가되었습니다.")
            changed.append(address)
    if workbook_digest(remainder) != workbook_digest(original):
        raise ValueError("검토 범위 밖의 셀 또는 문서 속성이 변경되었습니다.")
    return {"changed_cells": changed, "total": total}


def apply_and_reopen(original: dict, proposals: list[dict]) -> dict:
    """사전 승인 검사를 통과한 제안을 사본에 쓰고 검증한 JSON과 검사 결과를 반환한다."""
    draft = deepcopy(original)
    for proposal in proposals:
        row_number = proposal["claim"]["row"]
        row = draft["sheets"]["claims"]["cellData"][str(row_number - 1)]
        for key, value in zip(("4", "5", "6"), proposal["after"][0], strict=True):
            row[key] = {"v": value}
    text = json.dumps(draft, ensure_ascii=False, allow_nan=False)
    reopened = json.loads(text)
    checks = verify_reopened(original, reopened, proposals)
    return {"workbook": reopened, **checks}
