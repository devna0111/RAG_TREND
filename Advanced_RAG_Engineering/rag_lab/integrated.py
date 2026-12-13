"""12 · 같은 질문에 단일 검색, 그래프, 복구, 통합 구성의 실행 기록을 남긴다."""

import argparse
import json
from random import Random

from rag_lab.agent import run_agent
from rag_lab.evaluation import Case, abstention_score, development_cases, final_cases, recall_at_k
from rag_lab.foundations.step_01_load_documents import load_documents
from rag_lab.graph_search import graph_search
from rag_lab.hybrid import retrieve
from rag_lab.routing import BASELINE, choose_route


def run_variant(question: str, variant: str, *, k: int = 3) -> dict:
    """A~D 중 하나를 실행한다. 검색 도구는 질문만 받고 정답과 문항 ID는 받지 않는다."""
    route = choose_route(question)
    if variant in ("A", "C"):
        route = BASELINE
    elif variant == "B":
        route = "global" if route == "global" else "local"
    elif variant != "D":
        raise ValueError("구성은 A, B, C, D 중 하나입니다.")
    if route == "format":
        return {"route": route, "searches": [], "claims": [], "missing": [],
                "status": "skipped", "stop_reason": "format_only"}

    documents = load_documents()

    def search(query: str) -> list[str]:
        if route in ("local", "global"):
            return graph_search(query, documents, compare=route == "global")
        return retrieve(query, route, documents)

    budget = 1 if variant in ("A", "B") else 2
    return run_agent(question, search, route=route, k=k, budget=budget)


def evaluate_case(case: Case, variant: str) -> dict:
    """첫 검색 Recall@K와 최종 상태를 분리한다. 온전한 정답 여부는 사람이 판정한다."""
    result = run_variant(case.question, variant, k=case.k)
    searches = result["searches"]
    first = searches[0]["document_ids"] if searches else []
    recall = None
    if searches and "error" not in searches[0]:
        recall = recall_at_k(first, case.groups, case.k)
    return {
        "case": case.case_id, "variant": variant, "k": case.k,
        "first_recall": recall, "abstained_correctly": abstention_score(result["status"], case.groups),
        **result,
    }


def main() -> None:
    """기본 실행은 개발용 Q만 쓴다. --final은 설정 고정 후 별도로 실행한다."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--final", action="store_true", help="실습서 08의 T 문항 평가")
    parser.add_argument("--detail", action="store_true", help="검색어와 인용을 포함한 JSON 출력")
    args = parser.parse_args()
    cases = final_cases() if args.final else development_cases()
    trials = [(case, variant) for case in cases for variant in "ABCD"]
    if args.final:
        Random(42).shuffle(trials)
    for case, variant in trials:
        row = evaluate_case(case, variant)
        if args.detail:
            print(json.dumps(row, ensure_ascii=False))
        else:
            print(case.case_id, variant, row["route"], "첫 Recall", row["first_recall"],
                  "검색 횟수", len(row["searches"]), row["status"], row["stop_reason"])


if __name__ == "__main__":
    main()
