"""07주차 · 검증된 관계와 검색 기록을 이용해 답변 근거를 추적한다."""

from collections.abc import Callable

from rag_lab.agent import run_agent
from rag_lab.hybrid import retrieve
from rag_lab.ontology import Fact
from rag_lab.routing import choose_route
from rag_lab.weekly import load_pipeline

VARIANTS = ("A", "B", "C", "D")


def plan_search(question: str, variant: str, baseline: str) -> tuple[str, int]:
    """정답표를 보지 않고 검색 방법과 최대 호출 횟수를 정한다."""
    route = choose_route(question)
    if variant == "A":
        return baseline, 1
    if variant == "B":
        return ("global" if route == "global" else "local"), 1
    if variant == "C":
        return baseline, 2
    if variant == "D":
        return (route if route in ("global", "local") else baseline), 2
    raise ValueError("구성은 A, B, C, D 중 하나여야 합니다.")


def evidence_ledger(searches: list[dict], documents: dict[str, str]) -> list[dict]:
    """첫 등장 순서로 대화 속 근거 번호를 정하고 중복 검색의 라운드를 보존한다."""
    entries = {}
    for event in searches:
        for doc_id in dict.fromkeys(event["document_ids"]):
            if doc_id not in documents:
                raise ValueError(f"현재 원문에 없는 검색 결과입니다. {doc_id}")
            if doc_id not in entries:
                entries[doc_id] = {
                    "evidence_id": f"e{len(entries) + 1}",
                    "doc_id": doc_id,
                    "rounds": [],
                }
            entries[doc_id]["rounds"].append(event["round"])
    return list(entries.values())


def answer(question: str, history: dict[int, dict], *, variant: str, k: int,
           tool: Callable[[str], list[str]] | None = None) -> dict:
    """질문에 답하고 검색어, 근거 번호, 인용, 미확인 항목을 남긴다.

    tool은 실패나 빈 결과를 재현할 때 주입한다. 실제 검색기에는 질의만 전달한다.
    6주차에서 제외한 관계는 검색으로 원문을 찾아도 답변에 사용할 수 없다.
    """
    documents = history[1]["documents"]
    approved = history[6]["validated"]
    if any(row not in history[1]["facts"] for row in approved):
        raise ValueError("검증된 관계와 시작할 때 확인한 원문 주석이 다릅니다.")
    facts = tuple(Fact(**row) for row in approved)
    route, budget = plan_search(question, variant, history[3]["baseline"])

    def search(query: str) -> list[str]:
        if route in ("local", "global"):
            return load_pipeline(5).search_graph(query, history[4], route)
        return retrieve(query, route, documents)

    result = run_agent(
        question, search if tool is None else tool, route=route, k=k, budget=budget,
        facts=facts, documents=documents, aliases=history[1]["aliases"],
    )
    ledger = evidence_ledger(result["searches"], documents)
    numbers = {entry["doc_id"]: entry["evidence_id"] for entry in ledger}
    citations = []
    for claim in result["claims"]:
        for doc_id in claim["source_ids"]:
            if doc_id not in numbers or claim["text"] != documents[doc_id]:
                raise ValueError("검색된 원문과 인용이 다릅니다.")
            citations.append({"evidence_id": numbers[doc_id], "doc_id": doc_id, "text": claim["text"]})

    return {
        "route": route, "budget": budget, "searches": result["searches"],
        "ledger": ledger, "citations": citations,
        "missing": [list(pair) for pair in result["missing"]],
        "status": result["status"], "stop_reason": result["stop_reason"],
    }


def compare_routes(questions: list[dict], history: dict[int, dict]) -> dict:
    """각 질문에 A~D를 실행한다. 문항 번호는 결과를 구별할 때만 사용한다."""
    trials = {}
    for item in questions:
        key = item["case_id"]
        if key in trials:
            raise ValueError(f"중복 문항입니다. {key}")
        trials[key] = {
            variant: answer(item["question"], history, variant=variant, k=item["k"])
            for variant in VARIANTS
        }
    return trials


def run(history: dict[int, dict]) -> dict:
    """개발 질문별 검색과 인용 기록을 8주차 채점용으로 돌려준다."""
    return {"trials": compare_routes(history[2]["cases"], history)}
