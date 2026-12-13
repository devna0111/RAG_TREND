"""11주차 · 답변과 권한을 검토해 정산표의 E~G열 변경안을 만든다."""

from copy import deepcopy
from hashlib import sha256
import json

from .step_01_check_evidence import check_evidence
from .step_02_review_target import review_target


def review_request(history: dict[int, dict], question_id: str, *, can_edit: bool) -> dict:
    """근거와 권한을 함께 확인한다. 보류 시 확인한 답변만, 통과 시 검토용 제안도 반환한다.

    can_edit은 실습 앱이 부여한 권한이다. 제안 생성만으로 원본이나 사본을 수정하지 않는다.
    """
    evidence = check_evidence(history, question_id)
    reasons = evidence["reasons"] + review_target(history, question_id, can_edit=can_edit)
    supported = evidence["supported"]
    if reasons:
        return {"supported": supported, "reasons": reasons, "proposal": None}

    request = history[9]["requests"][question_id]
    target = history[10]["targets"][question_id]
    workbook = history[10]["workbook"]
    claim = request["claim"]
    form, approver = supported["제출 필요"], supported["승인자"]
    sources = [form["doc_id"], approver["doc_id"]]
    proposal = {
        "question_id": question_id,
        "selected": history[9]["selected"],
        "base_version": 1,
        "workbook_id": workbook["id"],
        "sheet_id": workbook["sheets"]["claims"]["id"],
        "claim": deepcopy(claim),
        "range": target["range"],
        "before": deepcopy(target["before"]),
        "after": [[form["value"], approver["value"], ",".join(sources)]],
        "evidence": {f'E{claim["row"]}': sources[0], f'F{claim["row"]}': sources[1]},
        "sources": {doc_id: history[1]["documents"][doc_id] for doc_id in sources},
    }
    # 같은 제안의 재전송을 식별한다. 해시에는 검토자의 승인 권한이 없다.
    payload = json.dumps(proposal, ensure_ascii=False, sort_keys=True, allow_nan=False)
    proposal["proposal_id"] = sha256(payload.encode("utf-8")).hexdigest()
    return {"supported": supported, "reasons": [], "proposal": proposal}


def run(history: dict[int, dict]) -> dict:
    """세 요청을 검토해 답변, 보류 사유, 미승인 변경안과 그대로인 정산표를 반환한다."""
    answers, proposals, holds = {}, {}, {}
    for question_id in history[9]["requests"]:
        review = review_request(history, question_id, can_edit=True)
        answers[question_id] = review["supported"]
        if review["proposal"] is None:
            holds[question_id] = review["reasons"]
        else:
            proposals[question_id] = review["proposal"]
    return {
        "workbook": deepcopy(history[10]["workbook"]),
        "answers": answers,
        "proposals": proposals,
        "holds": holds,
    }
