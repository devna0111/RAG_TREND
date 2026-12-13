"""07 · 첫 검색으로 확인한 사실을 보존하고 비어 있는 항목만 다시 찾는다."""

from rag_lab.knowledge_graph import ALIASES
from rag_lab.ontology import FACTS, TYPES, Fact
from rag_lab.routing import requested_fields


def inspect_evidence(question: str, document_ids: list[str], *, facts=FACTS,
                     aliases=ALIASES) -> tuple[list[Fact], list[tuple[str, str]]]:
    """가져온 문서의 검토된 주석 안에서 사실을 찾고, 미확인 항목의 검색어 재료를 돌려준다."""
    visible = [fact for fact in facts if fact.doc_id in document_ids]
    known = {(fact.subject, fact.relation): fact for fact in visible}
    supported, missing = [], []
    for subject, relation in requested_fields(question):
        if relation == "승인자" and TYPES.get(subject) == "분실 상황":
            # 지역만 알 때는 실제로 찾은 서류를 통해서만 승인자로 이동한다.
            form = known.get((subject, "제출 필요"))
            if form:
                subject = aliases.get(form.value, form.value)
        fact = known.get((subject, relation))
        if fact:
            supported.append(fact)
        else:
            missing.append((subject, relation))
    return supported, missing


def repair_query(missing: list[tuple[str, str]]) -> str | None:
    """첫 번째 빈칸의 검색어를 만든다. 모호한 대상에는 검색어를 꾸며 내지 않는다."""
    if not missing:
        return None
    subject, relation = missing[0]
    if subject == "미지정":
        return None
    return f"{subject} {relation}"


def main() -> None:
    """처음 찾은 서류를 보존하고 누락된 승인자만 다시 검색한다."""
    from rag_lab.foundations.step_01_load_documents import load_documents
    from rag_lab.hybrid import retrieve
    from rag_lab.routing import BASELINE

    question = "국내 출장 영수증을 잃어버렸다. 필요 서류와 승인자는?"
    seen = ["D01", "D06", "D04"]
    found, missing = inspect_evidence(question, seen)
    query = repair_query(missing)
    print("첫 결과", [edge.value for edge in found], "추가 검색어", query)
    if query:
        seen.extend(retrieve(query, BASELINE, load_documents())[:3])
    found, missing = inspect_evidence(question, seen)
    print("최종 근거", [(edge.value, edge.doc_id) for edge in found], "빈칸", missing)


if __name__ == "__main__":
    main()
