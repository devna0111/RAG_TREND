"""04 · 손으로 만든 소형 그래프에서 특정 경로와 범주별 근거를 비교한다."""

import csv
import re

from rag_lab import COURSE
from rag_lab.hybrid import retrieve
from rag_lab.knowledge_graph import ALIASES, follow_path
from rag_lab.ontology import FACTS


def expand_neighbors(seeds: list[str], *, facts=FACTS) -> list[str]:
    """시작 문서의 도착점에서 출발하는 관계를 한 단계 더 읽고 출처를 합친다."""
    documents = list(dict.fromkeys(seeds))
    for edge in facts:
        if edge.doc_id not in seeds:
            continue
        node = ALIASES.get(edge.value, edge.value)
        for neighbor in facts:
            if neighbor.subject == node and neighbor.doc_id not in documents:
                documents.append(neighbor.doc_id)
    return documents


def group_procedures() -> dict[str, list[str]]:
    """국내·해외 서류와 승인 경로를 각각 찾고 공통 지급 조건을 별도로 모은다."""
    groups = {}
    for region in ("국내", "해외"):
        path = follow_path(f"{region} 영수증 분실", ["제출 필요", "승인자"])
        groups[region] = [edge.doc_id for edge in path]
    groups["공통"] = [edge.doc_id for edge in follow_path("출장비 지급", ["지급 담당"])]
    return groups


def graph_search(question: str, documents: dict[str, str], *, compare: bool) -> list[str]:
    """비교 질문은 지역별로 모으고, 나머지는 첫 검색 결과의 이웃부터 읽는다."""
    if compare:
        groups = group_procedures()
        ranking = [doc for group in groups.values() for doc in group]
    else:
        seeds = retrieve(question, "vector", documents)
        ranking = expand_neighbors(seeds[:1]) + seeds[1:]
    return [doc for doc in dict.fromkeys(ranking) if doc in documents]


def trace_sample_relation() -> tuple[str, str, list[str]]:
    """선택 실습에서 GraphRAG 예제 CSV 첫 관계를 원문 조각 번호까지 추적한다."""
    folder = COURSE / "[학습참고]" / "graphrag" / "tests" / "verbs" / "data"
    with (folder / "relationships.csv").open(encoding="utf-8-sig", newline="") as stream:
        edge = next(csv.DictReader(stream))
    # 한 셀 안에서 인용된 ID들이 줄바꿈으로 구분된다.
    unit_ids = re.findall(r"'([^']+)'", edge["text_unit_ids"])
    if not unit_ids:
        raise ValueError("text_unit_ids의 구분 방식을 확인하세요.")
    with (folder / "text_units.csv").open(encoding="utf-8-sig", newline="") as stream:
        units = {row["id"]: row["human_readable_id"] for row in csv.DictReader(stream)}
    return edge["source"], edge["target"], [units[uid] for uid in unit_ids]


if __name__ == "__main__":
    print("이웃 확장", expand_neighbors(["D01"]))
    print("지역별 비교", group_procedures())
