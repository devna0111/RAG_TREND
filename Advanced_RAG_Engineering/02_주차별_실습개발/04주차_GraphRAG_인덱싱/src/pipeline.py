"""4주차 · 원문 주석에 출처를 붙이고 검색에서 놓친 근거를 그래프에서 추적한다."""

from rag_lab.foundations.step_02_chunk_documents import chunk_documents
from rag_lab.ontology import TYPES


def build_text_units(documents: dict[str, str]) -> dict:
    """짧은 규정 한 건을 한 조각으로 만들고 원문 글자 범위 [start, end)를 기록한다."""
    if not documents or any(not text.strip() for text in documents.values()):
        raise ValueError("빈 문서나 빈 원문 모음은 인덱싱할 수 없습니다.")
    size = max(map(len, documents.values()))
    return {
        f"U-{part.doc_id}": {
            "document_id": part.doc_id, "start": part.start, "end": part.end, "text": part.text,
        }
        for part in chunk_documents(documents, size=size, overlap=0)
    }


def build_graph(text_units: dict, facts: list[dict], aliases: dict) -> dict:
    """주석의 원래 이름과 탐색용 이름을 분리한다. 출처 없는 관계는 거부한다."""
    unit_by_doc = {unit["document_id"]: key for key, unit in text_units.items()}
    entities, relationships = {}, {}
    for number, fact in enumerate(facts, start=1):
        unit_id = unit_by_doc.get(fact["doc_id"])
        if unit_id is None:
            raise ValueError(f"원문 조각이 없는 관계입니다. {fact['doc_id']}")
        for label in (fact["subject"], fact["value"]):
            name = aliases.get(label, label)
            entity = entities.setdefault(name, {
                "type": TYPES.get(name, "미분류"), "labels": [], "text_unit_ids": [],
            })
            if label not in entity["labels"]:
                entity["labels"].append(label)
            if unit_id not in entity["text_unit_ids"]:
                entity["text_unit_ids"].append(unit_id)
        relationships[f"R{number:02}"] = {
            "source": aliases.get(fact["subject"], fact["subject"]),
            "target": aliases.get(fact["value"], fact["value"]),
            "subject": fact["subject"], "relation": fact["relation"],
            "value": fact["value"], "condition": fact["condition"], "text_unit_id": unit_id,
        }
    return {"entities": entities, "relationships": relationships}


def group_connected_entities(relationships: dict) -> dict:
    """관계 방향을 잠시 무시하고 연결된 개체와 관계 ID를 한 묶음씩 반환한다."""
    neighbors = {}
    for edge in relationships.values():
        source, target = edge["source"], edge["target"]
        neighbors.setdefault(source, set()).add(target)
        neighbors.setdefault(target, set()).add(source)

    communities, visited = {}, set()
    for root in neighbors:
        if root in visited:
            continue
        members, pending = set(), [root]
        while pending:
            node = pending.pop()
            if node in members:
                continue
            members.add(node)
            pending.extend(neighbors[node] - members)
        visited.update(members)
        communities[f"C{len(communities) + 1:02}"] = {
            "entity_names": sorted(members),
            "relationship_ids": [
                key for key, edge in relationships.items() if edge["source"] in members
            ],
        }
    return communities


def write_reports(communities: dict, relationships: dict) -> dict:
    """연결된 관계의 원래 표현과 조건을 모아 커뮤니티마다 요약 한 건을 만든다."""
    reports = {}
    for number, (key, group) in enumerate(communities.items(), start=1):
        lines = []
        for edge_id in group["relationship_ids"]:
            edge = relationships[edge_id]
            claim = f"{edge['subject']} → {edge['relation']} → {edge['value']}"
            if edge["condition"]:
                claim += f" ({edge['condition']})"
            lines.append(claim)
        reports[f"P{number:02}"] = {"community_id": key, "summary": "\n".join(lines)}
    return reports


def trace_relation(index: dict, relationship_id: str) -> dict:
    """관계에서 조각을 거쳐 원문을 복원한다. 끊긴 ID는 KeyError, 본문 불일치는 ValueError다."""
    edge = index["relationships"][relationship_id]
    unit_id = edge["text_unit_id"]
    unit = index["text_units"][unit_id]
    doc_id = unit["document_id"]
    document = index["documents"][doc_id]
    start, end = unit["start"], unit["end"]
    if not 0 <= start < end <= len(document) or document[start:end] != unit["text"]:
        raise ValueError(f"{unit_id}의 원문 위치와 본문을 확인하세요.")
    return {
        "relationship_id": relationship_id, "text_unit_id": unit_id,
        "doc_id": doc_id, "text": unit["text"],
    }


def trace_missed_groups(cases: list[dict], rankings: dict, index: dict) -> list[dict]:
    """기준 검색 상위 K에 없는 필수 묶음별로 순위 밖 후보와 그래프 출처를 대조한다."""
    sources = [trace_relation(index, key) for key in index["relationships"]]
    misses = []
    for case in cases:
        ranking = rankings[case["case_id"]]
        k = case["k"]
        for group in case["groups"]:
            if set(group).isdisjoint(ranking[:k]):
                misses.append({
                    "case_id": case["case_id"], "k": k, "group": list(group),
                    "below_k": [doc for doc in ranking[k:] if doc in group],
                    "sources": [row for row in sources if row["doc_id"] in group],
                })
    return misses


def run(history: dict[int, dict]) -> dict:
    """1주차 주석으로 인덱스를 만든 뒤 2주차 기준과 3주차 순위로 누락 원인을 조사한다."""
    first = history[1]
    units = build_text_units(first["documents"])
    graph = build_graph(units, first["facts"], first["aliases"])
    groups = group_connected_entities(graph["relationships"])
    reports = write_reports(groups, graph["relationships"])
    index = {
        "documents": dict(first["documents"]), "text_units": units, **graph,
        "communities": groups, "community_reports": reports,
    }
    # 정답 묶음은 완성한 인덱스를 검사할 때만 사용한다.
    baseline = history[3]["baseline"]
    rankings = history[3]["rankings"][baseline]
    misses = trace_missed_groups(history[2]["cases"], rankings, index)
    return {**index, "baseline": baseline, "missed_groups": misses}
