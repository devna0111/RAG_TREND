"""05 · 개발 질문으로 검색 조합을 비교한다. 답변 품질 평가는 분리한다."""

import csv
from statistics import mean

from rag_lab import COURSE
from rag_lab.evaluation import development_cases, recall_at_k
from rag_lab.foundations.step_01_load_documents import load_documents
from rag_lab.hybrid import retrieve

# 값은 검색 채널 수다. 재정렬은 검색 호출에서 제외하고 동점일 때 따로 고려한다.
CHANNELS = {"bm25": 1, "vector": 1, "rrf": 2, "rerank": 2}


def compare_methods() -> dict[str, dict[str, float]]:
    """검색기만 바꿔 Q별 Recall@K를 계산한다. 근거가 없는 질문은 제외한다."""
    documents = load_documents()
    cases = development_cases()
    scores = {}
    for method in CHANNELS:
        scores[method] = {}
        for case in cases:
            ranking = retrieve(case.question, method, documents)
            recall = recall_at_k(ranking, case.groups, case.k)
            if recall is not None:
                scores[method][case.case_id] = recall
    return scores


def choose_method(scores: dict[str, dict[str, float]]) -> str:
    """평균 재현율, 적은 검색 채널, 재정렬 생략, 이름순으로 우선한다."""
    def priority(method: str):
        return (-mean(scores[method].values()), CHANNELS[method], method == "rerank", method)

    return min(scores, key=priority)


def read_legacy_summary() -> list[tuple[str, str]]:
    """선택 실습에서 AutoRAG Legacy 예제 CSV의 단계와 채택 모듈을 읽는다."""
    example = COURSE / "[학습참고]" / "AutoRAG" / "legacy" / "tests" / "resources"
    path = example / "result_project" / "0" / "summary.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [(row["node_type"], row["best_module_name"]) for row in csv.DictReader(stream)]


if __name__ == "__main__":
    scores = compare_methods()
    for name, values in scores.items():
        print(name, values, "평균", round(mean(values.values()), 3))
    print("검색 기준 후보", choose_method(scores))
