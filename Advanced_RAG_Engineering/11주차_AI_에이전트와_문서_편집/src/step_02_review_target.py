"""사용자가 요청한 세 칸을 편집해도 되는지 현재 상태와 대조한다."""

from rag_lab.weekly import load_pipeline


def review_target(history: dict[int, dict], question_id: str, *, can_edit: bool) -> list[str]:
    """권한, 건 정보, 현재 셀과 10주차 검산 결과를 확인해 보류 사유를 나열한다."""
    claims, cells = load_pipeline(9), load_pipeline(10)
    request = history[9]["requests"][question_id]
    workbook = history[10]["workbook"]
    target = claims.REQUESTS[question_id]
    reasons = []
    if can_edit is not True:
        reasons.append("no_edit_permission")
    if request["columns"] != "EFG" or target["columns"] != "EFG":
        reasons.append("protected_columns")
    try:
        claim = claims.read_claim(workbook, target["claim_id"])
        current = cells.inspect_target(workbook, claim["claim_id"], request["columns"])
        total = cells.check_total(workbook)
    except ValueError:
        return reasons + ["invalid_workbook"]
    if claim != request["claim"] or claim["region"] != target["region"] or claim["receipt"] != "분실":
        reasons.append("claim_changed")
    if current != history[10]["targets"][question_id]:
        reasons.append("target_changed")
    if request["columns"] == "EFG" and current["occupied"]:
        reasons.append("occupied_cells")
    restored_won = history[10]["formula_trials"][-1]["expected_won"]
    if workbook != history[9]["workbook"] or total["expected_won"] != restored_won:
        reasons.append("snapshot_changed")
    return reasons
