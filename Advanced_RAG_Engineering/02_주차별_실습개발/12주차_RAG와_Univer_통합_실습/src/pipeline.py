"""12주차 · 검토한 변경만 사본에 반영하고 중복 요청과 저장 후 손실을 검사한다."""

from copy import deepcopy

from rag_lab.weekly import load_pipeline

from .step_01_check_approval import check_approval, completion_record
from .step_02_apply_and_reopen import apply_and_reopen, verify_reopened


def initial_state(history: dict[int, dict]) -> dict:
    """11주차의 정산표를 복제해 앱 버전 1과 빈 완료 기록으로 시작한다."""
    return {"workbook": deepcopy(history[11]["workbook"]), "version": 1, "completed": {}}


def apply_review(
    history: dict[int, dict], state: dict, decisions: dict[str, str | None], *, can_edit: bool
) -> dict:
    """검토 결정을 한 묶음으로 적용해 상태, 실제 변경 셀과 다음 사본을 돌려준다.

    decisions는 질문별 승인 제안 ID 또는 거절을 뜻하는 None이다. 상태를 제자리에서
    바꾸지 않는다. 완료 기록과 사본은 재시도할 때 함께 전달해야 한다.
    """
    status = check_approval(history, state, decisions, can_edit=can_edit)
    if status != "ready":
        return {"status": status, "changed_cells": [], "state": deepcopy(state)}

    proposals = [history[11]["proposals"][key] for key in decisions]
    try:
        result = apply_and_reopen(state["workbook"], proposals)
    except ValueError as error:
        return {
            "status": "verification_failed",
            "reason": str(error),
            "changed_cells": [],
            "state": deepcopy(state),
        }
    version = state["version"] + 1
    completed = deepcopy(state["completed"])
    for proposal in proposals:
        completed[proposal["proposal_id"]] = completion_record(result["workbook"], version)
    return {
        "status": "applied",
        "changed_cells": result["changed_cells"],
        "state": {"workbook": result["workbook"], "version": version, "completed": completed},
    }


def compare_scenarios(history: dict[int, dict], approvals: dict) -> dict:
    """사례별로 초기 사본을 분리한다. 중복 시험만 최초 성공 때 받은 상태로 이어 간다."""
    initial = initial_state(history)
    scenarios = {}

    def record(name, decisions, *, previous=initial, source=history, can_edit=True):
        result = apply_review(source, previous, decisions, can_edit=can_edit)
        scenarios[name] = {
            "status": result["status"],
            "changed_cells": result["changed_cells"],
            "version": result["state"]["version"],
        }
        return result["state"]

    record("read_only", {})
    record("unsupported_limit", {"Q05": None})
    if "Q02" in approvals:
        domestic = {"Q02": approvals["Q02"]}
        committed = record("domestic", domestic)
        record("duplicate", domestic, previous=committed)
        record("rejected", {"Q02": None})
        record("permission_denied", domestic, can_edit=False)
        record("stale_version", domestic, previous={**initial, "version": 2})
        moved = deepcopy(initial)
        rows = moved["workbook"]["sheets"]["claims"]["cellData"]
        rows["1"], rows["2"] = rows["2"], rows["1"]
        record("row_moved", domestic, previous=moved)

        partial = deepcopy(history[8]["answers"]["Q02"])
        partial["status"] = "partial"
        form = history[11]["answers"]["Q02"]["제출 필요"]
        partial["citations"] = [c for c in partial["citations"] if c["doc_id"] == form["doc_id"]]
        answers = {**history[8]["answers"], "Q02": partial}
        missing = {**history, 8: {**history[8], "answers": answers}}
        requests = load_pipeline(9).link_requests(missing, history[9]["workbook"])
        missing[9] = {**history[9], "requests": requests}
        missing[11] = load_pipeline(11).run(missing)
        record("missing_approver", domestic, source=missing)
        scenarios["missing_approver"]["supported"] = missing[11]["answers"]["Q02"]
    if "Q03" in approvals:
        overseas = {"Q03": approvals["Q03"]}
        record("overseas", overseas)
        altered = {**history, 11: deepcopy(history[11])}
        payment = history[11]["answers"]["Q03"]["지급 담당"]
        proposal = altered[11]["proposals"]["Q03"]
        proposal["after"][0][1] = payment["value"]
        proposal["evidence"][f'F{proposal["claim"]["row"]}'] = payment["doc_id"]
        record("payer_as_approver", overseas, source=altered)
    return scenarios


def run(history: dict[int, dict]) -> dict:
    """모의 승인된 국내·해외 제안을 한 번에 검토하고 JSON 왕복 검증을 마친 사본을 반환한다."""
    initial = initial_state(history)
    # 실습의 고정 입력이다. 운영 환경의 승인 기록은 인증된 앱이 검토자에게서 받아야 한다.
    proposals = history[11]["proposals"]
    approvals = {key: proposals[key]["proposal_id"] for key in ("Q02", "Q03") if key in proposals}
    result = apply_review(history, initial, approvals, can_edit=True)
    state = result["state"]
    applied = [proposals[key] for key in approvals] if result["status"] == "applied" else []
    checks = verify_reopened(initial["workbook"], state["workbook"], applied)
    return {
        "selected": history[9]["selected"],
        "mode": "simulated_approval_json",
        "status": result["status"],
        "holds": deepcopy(history[11]["holds"]),
        **state,
        **checks,
        "scenarios": compare_scenarios(history, approvals),
    }
