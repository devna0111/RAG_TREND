"""01주차 · 근거 문장과 유형을 확인하고 영수증 분실에서 승인자까지 따라간다."""

from dataclasses import asdict

from rag_lab.foundations.step_01_load_documents import load_documents
from rag_lab.knowledge_graph import ALIASES, follow_path
from rag_lab.ontology import FACTS, SCHEMA, Fact, allows_relation
from rag_lab.verification import verify_fact


def locate_evidence(fact: Fact, documents: dict[str, str]) -> dict:
    """검토한 관계의 목적어와 조건 위치를 [시작, 끝 제외]로 찾는다.

    유형, 출처, 사람의 주석 또는 원문 표현이 맞지 않으면 ValueError를 낸다.
    주어는 조사와 생략된 단어를 고려해 각 낱말의 존재만 확인한다.
    """
    if not allows_relation(fact):
        raise ValueError(f"{fact.doc_id}의 관계 방향과 주어·목적어 유형을 확인하세요.")
    status = verify_fact(fact, list(documents))
    if status != "supported":
        raise ValueError(f"{fact.doc_id}의 출처와 조건을 포함한 주석을 확인하세요. ({status})")

    text = documents[fact.doc_id]
    if any(word not in text for word in fact.subject.split()):
        raise ValueError(f"{fact.doc_id}에서 주어의 표현을 찾을 수 없습니다.")

    def span(phrase: str) -> list[int]:
        start = text.find(phrase)
        if start < 0:
            raise ValueError(f"{fact.doc_id}에서 ‘{phrase}’ 표현을 찾을 수 없습니다.")
        return [start, start + len(phrase)]

    return {
        "doc_id": fact.doc_id,
        "value_span": span(fact.value),
        "condition_span": span(fact.condition) if fact.condition else None,
    }


def approval_paths(facts: tuple[Fact, ...], aliases: dict[str, str]) -> dict:
    """제출 서류와 승인자의 근거 ID를 별칭 적용 전후로 비교한다.

    연결이 없으면 그 직전까지 기록하고, 후보가 여럿이면 follow_path의 오류를 전달한다.
    """
    paths = {}
    relations = ["제출 필요", "승인자"]
    for fact in facts:
        if fact.relation != relations[0]:
            continue
        start = fact.subject
        exact = follow_path(start, relations, facts=facts, aliases={})
        linked = follow_path(start, relations, facts=facts, aliases=aliases)
        paths[start] = {
            "exact": [edge.doc_id for edge in exact],
            "linked": [edge.doc_id for edge in linked],
        }
    return paths


def run(history: dict[int, dict]) -> dict:
    """학습계획의 원문과 검토한 관계표를 연결해 2주차 채점 기준의 출처를 만든다.

    첫 주는 이전 결과를 읽지 않는다. 관계가 빠진 원문이 있으면 진행을 중단한다.
    """
    documents = load_documents()
    positions = [locate_evidence(fact, documents) for fact in FACTS]
    if set(documents) != {fact.doc_id for fact in FACTS}:
        raise ValueError("관계표에서 빠진 원문이 있는지 확인하세요.")
    paths = approval_paths(FACTS, ALIASES)
    return {
        "documents": documents,
        "schema": {relation: list(types) for relation, types in SCHEMA.items()},
        "facts": [asdict(fact) for fact in FACTS],
        "positions": positions,
        "aliases": dict(ALIASES),
        "paths": paths,
    }
