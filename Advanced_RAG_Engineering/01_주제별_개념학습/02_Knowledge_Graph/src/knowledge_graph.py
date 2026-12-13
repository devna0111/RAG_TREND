"""02 · 근거가 남는 관계 탐색과 개정 규정의 날짜 필터."""

import json
from datetime import date

from rag_lab import EXPERIMENTS
from rag_lab.ontology import FACTS, Fact

# 이 규정에서만 검토한 별칭이다. '확인서'라는 공통 접미사로 합치지 않는다.
ALIASES = {"현지 업체의 재발급 확인서": "재발급 확인서"}


def follow_path(start: str, relations: list[str], *, facts=FACTS, aliases=ALIASES) -> list[Fact]:
    """관계 순서대로 따라간다. 끊기면 확인한 경로까지만, 갈림길이면 오류를 반환한다."""
    node = start
    path = []
    for relation in relations:
        node = aliases.get(node, node)
        edges = [f for f in facts if f.subject == node and f.relation == relation]
        if not edges:
            break
        if len(edges) > 1:
            raise ValueError("시점과 적용 범위를 좁혀 관계를 하나로 정하세요.")
        path.append(edges[0])
        node = edges[0].value
    return path


def is_applicable(metadata: dict, departure: date, region: str) -> bool:
    """공포된 해당 지역·공통 규정에 출발일을 적용한다. 종료일 당일은 제외한다."""
    end = metadata["valid_until"]
    return (
        metadata["status"] == "공포"
        and metadata["region"] in (region, "공통")
        and date.fromisoformat(metadata["valid_from"]) <= departure
        and (end is None or departure < date.fromisoformat(end))
    )


def filter_versions(ranking: list[str], departure: date, region: str) -> list[str]:
    """개정 규정 V의 순위를 유지하며 조건에 맞는 원문만 남긴다."""
    source = EXPERIMENTS / "개정규정.jsonl"
    records = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines()]
    metadata = {row["doc_id"]: row["metadata"] for row in records}
    return [doc for doc in ranking if is_applicable(metadata[doc], departure, region)]


def main() -> None:
    """서류 별칭의 유무와 출발일 변경이 근거 목록에 미치는 영향을 출력한다."""
    for mapping in ({}, ALIASES):
        path = follow_path("해외 영수증 분실", ["제출 필요", "승인자"], aliases=mapping)
        print([(edge.doc_id, edge.value) for edge in path])
    order = ["V04", "V02", "V05", "V01", "V03", "V06"]
    for day in (date(2026, 6, 30), date(2026, 7, 1)):
        print(day, filter_versions(order, day, "국내")[:3])


if __name__ == "__main__":
    main()
