"""6주차 · 검색된 관계의 유형, 내용, 조건과 출처를 검증하고 다음 검색을 결정한다."""

from rag_lab.correction import inspect_evidence, repair_query
from rag_lab.ontology import Fact, allows_relation


def collect_local_candidates(index: dict, results: dict) -> list[dict]:
    """5주차 Local 상위 K에 실제로 노출된 관계만 4주차 순서로 한 번씩 복원한다."""
    selected = set()
    for methods in results.values():
        context = methods["local"]
        for edge_id in context["relationship_ids"]:
            edge = index["relationships"][edge_id]
            doc_id = index["text_units"][edge["text_unit_id"]]["document_id"]
            if doc_id in context["top_k"]:
                selected.add(edge_id)

    candidates = []
    for key, edge in index["relationships"].items():
        if key in selected:
            doc_id = index["text_units"][edge["text_unit_id"]]["document_id"]
            candidates.append({
                "subject": edge["subject"], "relation": edge["relation"], "value": edge["value"],
                "doc_id": doc_id, "condition": edge["condition"],
            })
    return candidates


def review_fact(candidate: dict, references: list[dict], documents: dict) -> dict:
    """후보를 사람의 원문 주석과 비교한다. 교정안은 근거가 유일할 때만 별도로 제시한다."""
    claim = Fact(**candidate)
    matches = [
        row for row in references
        if row["subject"] == claim.subject and row["relation"] == claim.relation
    ]
    errors = []
    if not allows_relation(claim):
        errors.append("type_mismatch")
    correction = None
    if not matches:
        errors.append("unknown_relation")
    elif len(matches) > 1:
        errors.append("ambiguous_reference")
    else:
        expected = matches[0]
        if claim.value != expected["value"]:
            errors.append("wrong_value")
        if claim.condition != expected["condition"]:
            errors.append("wrong_condition")
        if claim.doc_id != expected["doc_id"]:
            errors.append("wrong_source")
        text = documents.get(expected["doc_id"], "")
        if not text or expected["value"] not in text or expected["condition"] not in text:
            errors.append("stale_source")
        elif errors and allows_relation(Fact(**expected)):
            correction = dict(expected)
    return {"candidate": dict(candidate), "errors": errors, "correction": correction}


def make_error_examples(candidates: list[dict]) -> list[dict]:
    """승인자와 지급 관계의 복사본에 직책 혼동, 출처 교체, 유형 오류와 조건 누락을 심는다."""
    approvals = [row for row in candidates if row["relation"] == "승인자"]
    payments = [row for row in candidates if row["relation"] == "지급 담당"]
    examples = []
    if len(approvals) >= 2:
        first, other = approvals[:2]
        examples.extend([
            {**first, "value": other["value"]},
            {**first, "doc_id": other["doc_id"]},
        ])
    if approvals and payments:
        examples.append({**approvals[0], "value": payments[0]["value"]})
    for payment in payments:
        if payment["condition"]:
            examples.append({**payment, "condition": ""})
    return examples


def plan_next_action(question: str, top_k: list[str], validated: list[dict], aliases: dict) -> dict:
    """첫 결과의 빈칸과 검증된 전체 관계의 빈칸을 비교해 준비, 재검색, 보류를 구별한다."""
    facts = [Fact(**row) for row in validated]
    all_docs = [fact.doc_id for fact in facts]
    _, missing = inspect_evidence(question, top_k, facts=facts, aliases=aliases)
    _, unavailable = inspect_evidence(question, all_docs, facts=facts, aliases=aliases)
    action, query = "ready", None
    if unavailable:
        action = "hold"
    elif missing:
        action, query = "retry", repair_query(missing)
    return {
        "action": action, "query": query,
        "missing": [list(pair) for pair in missing],
        "unavailable": [list(pair) for pair in unavailable],
    }


def run(history: dict[int, dict]) -> dict:
    """5주차 Local 근거를 검증하고, Basic 결과만 보았을 때의 후속 조치를 질문별로 산출한다."""
    first = history[1]
    results = history[5]["results"]
    candidates = collect_local_candidates(history[4], results)
    reviews = [review_fact(row, first["facts"], first["documents"]) for row in candidates]
    validated = [row["candidate"] for row in reviews if not row["errors"]]
    examples = make_error_examples(validated)
    diagnostics = [review_fact(row, first["facts"], first["documents"]) for row in examples]
    actions = {}
    for case in history[2]["cases"]:
        case_id = case["case_id"]
        top_k = results[case_id]["basic"]["top_k"]
        actions[case_id] = plan_next_action(case["question"], top_k, validated, first["aliases"])
    return {
        "validated": validated, "rejected": [row for row in reviews if row["errors"]],
        "error_examples": diagnostics, "next_actions": actions,
    }
