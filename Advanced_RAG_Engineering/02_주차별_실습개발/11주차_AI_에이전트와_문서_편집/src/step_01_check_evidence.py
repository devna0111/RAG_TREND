"""답변에서 확인한 사실과 정산표에 쓸 수 있는 근거를 구분한다."""

from rag_lab.knowledge_graph import follow_path
from rag_lab.ontology import Fact, allows_relation
from rag_lab.weekly import load_pipeline


def check_evidence(history: dict[int, dict], question_id: str) -> dict:
    """원문, 검증된 사실, 인용을 대조하고 확인한 관계와 보류 사유를 반환한다.

    서류만 확인한 경우도 그 값은 답변용으로 남긴다. 해외 건의 지급 담당은
    별도 경로로 조회해 승인자 후보에 섞이지 않게 한다.
    """
    request = history[9]["requests"][question_id]
    answer = history[8]["answers"][question_id]
    reasons = []
    if history[9]["selected"] != history[8]["selected"]:
        return {"supported": {}, "reasons": ["selection_changed"]}
    if request["status"] != answer["status"] or request["citations"] != answer["citations"]:
        return {"supported": {}, "reasons": ["answer_changed"]}
    if answer["status"] != "answered":
        reasons.append(answer["status"])
    checked = load_pipeline(9).match_citations(
        answer["citations"], history[1]["documents"], history[6]["validated"]
    )
    if checked["facts"] != request["facts"] or checked["issues"] or request["issues"]:
        return {"supported": {}, "reasons": reasons + ["unverified_evidence"]}

    # 직책과 문서 ID가 맞아도 승인 대상 서류가 다른 경우를 원문 주석으로 걸러 낸다.
    if any(record not in history[1]["facts"] for record in checked["facts"]):
        return {"supported": {}, "reasons": reasons + ["annotation_mismatch"]}
    facts = [Fact(**record) for record in checked["facts"]]
    if not all(allows_relation(fact) for fact in facts):
        return {"supported": {}, "reasons": reasons + ["wrong_relation_type"]}
    if question_id == "Q05":
        # 이 답변은 하루 한도를 묻는다. 1회 한도나 실제 청구액으로 채울 수 없다.
        return {"supported": {}, "reasons": reasons or ["daily_limit_unsupported"]}

    aliases = history[1]["aliases"]
    start = f'{request["claim"]["region"]} 영수증 분실'
    try:
        path = follow_path(start, ["제출 필요", "승인자"], facts=facts, aliases=aliases)
        if len(path) < 2:
            reasons.append("missing_form_or_approver")
        if question_id == "Q03":
            payment = follow_path("출장비 지급", ["지급 담당"], facts=facts, aliases=aliases)
            if not payment or not payment[0].condition:
                reasons.append("missing_payment_or_condition")
            else:
                path.extend(payment)
    except ValueError:
        return {"supported": {}, "reasons": reasons + ["ambiguous_evidence"]}
    supported = {
        fact.relation: {"value": fact.value, "doc_id": fact.doc_id, "condition": fact.condition}
        for fact in path
    }
    return {"supported": supported, "reasons": reasons}
