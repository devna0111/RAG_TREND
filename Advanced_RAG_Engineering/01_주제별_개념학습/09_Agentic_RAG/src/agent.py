"""09 · 검색 도구를 바꿔 가며 두 번 이내에 멈추는 에이전트를 관찰한다."""

from collections.abc import Callable

from rag_lab.correction import inspect_evidence, repair_query
from rag_lab.foundations.step_01_load_documents import load_documents
from rag_lab.knowledge_graph import ALIASES
from rag_lab.ontology import FACTS
from rag_lab.verification import cite_verified


def decide_status(claims: list, missing: list, *, failed: bool) -> str:
    """부분 근거가 있는 경우와 전체 검색 실패, 정상 보류를 구분한다."""
    if claims:
        return "partial" if missing else "answered"
    return "error" if failed else "abstained"


def run_agent(question: str, search: Callable[[str], list[str]], *, route: str,
              k: int = 3, budget: int = 2, documents: dict[str, str] | None = None,
              facts=FACTS, aliases=ALIASES) -> dict:
    """호출 내역, 인용, 빈칸, 종료 원인을 반환한다.

    누적 실습에서는 한 실행의 원문, 검증된 관계와 별칭을 함께 전달한다.
    생략하면 기존 주제별 실습의 공통 자료를 쓴다.
    """
    if budget not in (1, 2) or k < 1:
        raise ValueError("검색은 1~2라운드, K는 1 이상입니다.")
    if documents is None:
        documents = load_documents()
    query = question
    seen, searches = [], []
    found, missing = inspect_evidence(question, seen, facts=facts, aliases=aliases)
    failed = False
    for turn in range(1, budget + 1):
        event = {"round": turn, "query": query, "document_ids": []}
        searches.append(event)
        try:
            hits = search(query)[:k]
        except OSError as error:
            event["error"] = type(error).__name__
            failed = True
            reason = "search_failed"
            break
        event["document_ids"] = hits
        if turn > 1 and set(hits).issubset(seen):
            reason = "no_new_evidence"
            break
        seen = list(dict.fromkeys(seen + hits))
        found, missing = inspect_evidence(question, seen, facts=facts, aliases=aliases)
        if not missing:
            reason = "evidence_complete"
            break
        if turn == budget:
            reason = "search_budget_exhausted"
            break
        query = repair_query(missing)
        if not query or query == question:
            reason = "no_new_query"
            break

    claims = cite_verified(found, seen, documents)
    return {
        "route": route, "searches": searches, "claims": claims, "missing": missing,
        "status": decide_status(claims, missing, failed=failed), "stop_reason": reason,
    }


def main() -> None:
    """미리 정한 검색 응답 두 번으로 인용과 종료 이유를 확인한다."""
    from pprint import pprint

    responses = iter([["D01", "D06", "D04"], ["D02", "D01"]])
    result = run_agent("국내 영수증 분실 시 필요 서류와 승인자는?",
                       lambda query: next(responses), route="mock")
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
