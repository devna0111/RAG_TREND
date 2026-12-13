"""5주차 · 동일한 그래프에서 네 가지 교육용 검색 경로와 근거 누락을 비교한다."""

from rag_lab.evaluation import recall_at_k
from rag_lab.hybrid import bm25, retrieve
from rag_lab.ontology import SCHEMA
from rag_lab.routing import requested_fields


METHODS = ("basic", "local", "global", "drift")


def _source_documents(index: dict, relationship_ids: list[str]) -> list[str]:
    documents = []
    for key in relationship_ids:
        unit_id = index["relationships"][key]["text_unit_id"]
        documents.append(index["text_units"][unit_id]["document_id"])
    return list(dict.fromkeys(documents))


def basic_context(question: str, index: dict) -> dict:
    """원문 조각의 두 글자 벡터로 최대 다섯 조각을 검색하고 원문 순위로 환산한다."""
    units = index["text_units"]
    unit_ids = retrieve(question, "vector", {key: row["text"] for key, row in units.items()})
    documents = [units[key]["document_id"] for key in unit_ids]
    return {"unit_ids": unit_ids, "document_ids": list(dict.fromkeys(documents))}


def local_context(question: str, index: dict, *, seed_count: int = 2, hops: int = 2) -> dict:
    """질문과 유사한 출발 개체마다 지정한 단계까지 순방향으로 관계와 원문을 찾는다."""
    if not 1 <= seed_count <= 5 or hops < 1:
        raise ValueError("출발 개체는 1~5개, 탐색 깊이는 1 이상이어야 합니다.")
    edges = index["relationships"]
    names = {edge["source"]: edge["source"] for edge in edges.values()}
    seeds = retrieve(question, "vector", names)[:seed_count]
    selected = []
    for seed in seeds:
        frontier = {seed}
        visited = set()
        for _ in range(hops):
            step = [key for key, edge in edges.items() if edge["source"] in frontier]
            selected.extend(step)
            visited.update(frontier)
            frontier = {edges[key]["target"] for key in step} - visited
            if not frontier:
                break
    relationship_ids = list(dict.fromkeys(selected))
    return {
        "seeds": seeds, "relationship_ids": relationship_ids,
        "document_ids": _source_documents(index, relationship_ids),
    }


def rank_reports(question: str, index: dict) -> list[str]:
    """질문에 업무 관계명을 덧붙이고 보고서 요약에 BM25를 적용해 보고서 ID를 반환한다."""
    # 미지정 질문에 붙는 '확인 필요'를 검색하면 '제출 필요' 보고서가 잘못 걸린다.
    relations = [relation for _, relation in requested_fields(question) if relation in SCHEMA]
    query = " ".join([question, *relations])
    summaries = {key: row["summary"] for key, row in index["community_reports"].items()}
    return bm25(query, summaries)


def global_context(question: str, index: dict) -> dict:
    """보고서 순위대로 커뮤니티의 모든 관계를 모아 평가에 필요한 원문 ID로 되짚는다."""
    reports = rank_reports(question, index)
    edges = []
    for key in reports:
        community_id = index["community_reports"][key]["community_id"]
        edges.extend(index["communities"][community_id]["relationship_ids"])
    return {
        "report_ids": reports, "relationship_ids": edges,
        "document_ids": _source_documents(index, edges),
    }


def drift_context(question: str, index: dict, *, budget: int = 3) -> dict:
    """보고서별로 질문에 명시된 대상 하나를 골라 예산 횟수만큼 Local 탐색을 반복한다."""
    if budget < 0:
        raise ValueError("후속 검색 예산은 0 이상이어야 합니다.")
    reports = rank_reports(question, index)
    fields = requested_fields(question)
    questions = {}
    for key in reports:
        community_id = index["community_reports"][key]["community_id"]
        names = index["communities"][community_id]["entity_names"]
        for subject, relation in fields:
            if subject in names:
                questions.setdefault(f"{subject} {relation}", key)
                break

    searches, documents = [], []
    for query, report_id in list(questions.items())[:budget]:
        context = local_context(query, index, seed_count=1)
        new_docs = [doc for doc in context["document_ids"] if doc not in documents]
        documents.extend(new_docs)
        searches.append({"report_id": report_id, "query": query, "new_docs": new_docs})
    return {
        "report_ids": reports, "follow_ups": searches, "budget_limited": len(questions) > budget,
        "document_ids": documents,
    }


def search_context(question: str, index: dict, method: str) -> dict:
    """검색 과정과 원문 순위를 함께 반환한다. 지원하지 않는 방식은 ValueError로 알린다."""
    if method == "basic":
        return basic_context(question, index)
    if method == "local":
        return local_context(question, index)
    if method == "global":
        return global_context(question, index)
    if method == "drift":
        return drift_context(question, index)
    raise ValueError(f"알 수 없는 그래프 검색 방식입니다. {method}")


def search_graph(question: str, index: dict, method: str) -> list[str]:
    """4주차 전체 결과와 방식 이름을 받아 중복 없는 원문 ID 순위를 반환한다."""
    return search_context(question, index, method)["document_ids"]


def run(history: dict[int, dict]) -> dict:
    """4주차 인덱스에서 개발 질문별로 네 방식을 실행한 뒤 동일한 K로 근거 회수를 채점한다."""
    index = history[4]
    results = {}
    for case in history[2]["cases"]:
        methods = {}
        for name in METHODS:
            context = search_context(case["question"], index, name)
            ranking = context["document_ids"]
            score = recall_at_k(ranking, case["groups"], case["k"])
            methods[name] = {**context, "top_k": ranking[:case["k"]], "recall": score}
        results[case["case_id"]] = methods

    recovered = []
    for miss in index["missed_groups"]:
        methods = results[miss["case_id"]]
        recovered.append({
            "case_id": miss["case_id"], "group": list(miss["group"]),
            "recovered_by": [
                name for name, row in methods.items() if set(miss["group"]).intersection(row["top_k"])
            ],
        })
    return {"results": results, "recovered_groups": recovered}
