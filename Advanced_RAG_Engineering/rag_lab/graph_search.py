"""04 · 손으로 만든 소형 그래프에서 특정 경로와 범주별 근거를 비교한다."""

import argparse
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


def _read_sample_rows(filename: str) -> list[dict[str, str]]:
    folder = COURSE / "[학습참고]" / "graphrag" / "tests" / "verbs" / "data"
    with (folder / filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _load_relation_and_units(number: int) -> tuple[dict, list[dict]]:
    edges = _read_sample_rows("relationships.csv")
    if not 1 <= number <= len(edges):
        raise ValueError(f"관계 번호는 1부터 {len(edges)}까지입니다.")
    edge = edges[number - 1]
    # 한 셀 안에서 인용된 ID들이 줄바꿈으로 구분된다.
    unit_ids = re.findall(r"'([^']+)'", edge["text_unit_ids"])
    if not unit_ids:
        raise ValueError("text_unit_ids의 구분 방식을 확인하세요.")
    units = {row["id"]: row for row in _read_sample_rows("text_units.csv")}
    return edge, [units[uid] for uid in unit_ids]


def trace_sample_relation() -> tuple[str, str, list[str]]:
    """선택 실습에서 GraphRAG 예제 CSV 첫 관계를 원문 조각 번호까지 추적한다."""
    edge, units = _load_relation_and_units(1)
    return edge["source"], edge["target"], [unit["human_readable_id"] for unit in units]


def print_sample_relation(number: int, *, full_text: bool) -> None:
    """1부터 센 관계의 개체 유형과 연결된 청크를 출력한다. 기본은 이름이 나온 두 줄까지다."""
    edge, units = _load_relation_and_units(number)
    print(edge["source"], "→", edge["target"], "가중치", edge["weight"])
    print(edge["description"])
    for entity in _read_sample_rows("entities.csv"):
        if entity["title"] in (edge["source"], edge["target"]):
            print(entity["title"], entity["type"])
    for unit in units:
        lines = unit["text"].splitlines()
        matches = [line for line in lines if edge["source"].casefold() in line.casefold()]
        print("청크", unit["human_readable_id"], "이름 포함", bool(matches))
        print(unit["text"] if full_text else "\n".join(matches[:2]))


def main() -> None:
    """기본 실행은 출장 규정을 다루고 --relation은 GraphRAG 예제 CSV를 읽는다."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--relation", type=int, help="확인할 관계의 순번. 첫 행은 1")
    parser.add_argument("--full-text", action="store_true", help="연결된 청크의 전체 원문 표시")
    args = parser.parse_args()
    if args.relation is not None:
        try:
            print_sample_relation(args.relation, full_text=args.full_text)
        except FileNotFoundError:
            parser.error("GraphRAG 예제 CSV를 찾지 못했습니다. 참고 서브모듈을 확인하세요.")
        except ValueError as error:
            parser.error(str(error))
        return
    if args.full_text:
        parser.error("--full-text에는 --relation 번호가 필요합니다.")
    print("이웃 확장", expand_neighbors(["D01"]))
    print("지역별 비교", group_procedures())


if __name__ == "__main__":
    main()
