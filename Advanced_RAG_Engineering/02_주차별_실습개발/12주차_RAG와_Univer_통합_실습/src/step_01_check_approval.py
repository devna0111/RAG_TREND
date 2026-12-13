"""검토자의 결정, 제안 내용, 적용 이력과 최신 정산표를 함께 확인한다."""

from hashlib import sha256
import json

from rag_lab.weekly import load_pipeline
from rag_lab.workbook import find_row


def workbook_digest(workbook: dict) -> str:
    """키 순서는 무시하고 직렬화한 표현이 다른 1, 1.0, true를 구별하는 지문을 구한다."""
    text = json.dumps(workbook, ensure_ascii=False, sort_keys=True, allow_nan=False)
    return sha256(text.encode("utf-8")).hexdigest()


def completion_record(workbook: dict, version: int) -> dict:
    """사본의 지문과 앱 버전을 완료 기록으로 반환한다."""
    return {"version": version, "sha256": workbook_digest(workbook)}


def check_approval(
    history: dict[int, dict], state: dict, decisions: dict[str, str | None], *, can_edit: bool
) -> str:
    """승인된 제안 ID 묶음이 현재 사본에 적용 가능한지 판정한다.

    decisions는 실습 앱이 수집한 질문별 제안 ID다. None은 거절, 빈 사전은 조회다.
    한 건이라도 승인 기록이나 검토 내용이 다르면 묶음 전체를 보류한다.
    """
    if not decisions:
        return "read_only"
    if can_edit is not True:
        return "permission_denied"
    reviewed = history[11]
    proposals = []
    for question_id, approved_id in decisions.items():
        proposal = reviewed["proposals"].get(question_id)
        if proposal is None:
            return "held"
        if approved_id is None:
            return "rejected"
        if approved_id != proposal["proposal_id"]:
            return "approval_mismatch"
        fresh = load_pipeline(11).review_request(history, question_id, can_edit=can_edit)
        if fresh["proposal"] != proposal:
            return "proposal_changed"
        proposals.append(proposal)

    workbook, version = state["workbook"], state["version"]
    if type(version) is not int or version < 1:
        return "invalid_version"
    previous = [state["completed"].get(proposal["proposal_id"]) for proposal in proposals]
    if any(record is not None for record in previous):
        # 응답을 놓쳤다면 완료 기록과 현재 사본이 같은지 먼저 확인한다.
        current = completion_record(workbook, version)
        return "already_applied" if all(record == current for record in previous) else "uncertain"
    for proposal in proposals:
        if proposal["base_version"] != version:
            return "stale_version"
        claim = proposal["claim"]
        try:
            if find_row(workbook, claim["claim_id"]) != claim["row"]:
                return "row_moved"
        except (KeyError, ValueError):
            return "claim_unavailable"
    current_digest = workbook_digest(workbook)
    if any(current_digest != workbook_digest(history[week]["workbook"]) for week in (10, 11)):
        return "workbook_changed"
    return "ready"
