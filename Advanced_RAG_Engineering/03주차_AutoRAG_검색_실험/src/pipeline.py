"""03주차 · 로컬 검색 네 방식을 같은 질문과 근거 묶음으로 비교한다."""

from statistics import mean

from rag_lab.evaluation import precision_at_k, recall_at_k
from rag_lab.hybrid import retrieve
from rag_lab.tuning import CHANNELS, choose_method


def score_ranking(ranking: list[str], case: dict) -> dict:
    """후보 순서 전체를 받아 K 안의 지표와 K에서 빠진 근거 묶음을 반환한다.

    빈 후보도 채점하되 근거가 없는 질문은 답변 단계까지 미채점으로 둔다.
    잘못된 K와 빈 내부 묶음은 recall_at_k에서 거부한다.
    """
    groups, k = case["groups"], case["k"]
    recall = recall_at_k(ranking, groups, k)
    if recall is None:
        return {"abstention_correct": None}

    relevant = {doc_id for group in groups for doc_id in group}
    precision = precision_at_k(ranking, relevant, k)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    first_hits = []
    below_k = []
    absent = []
    for group in groups:
        rank = next((i for i, doc in enumerate(ranking, start=1) if doc in group), None)
        if rank is None:
            absent.append(list(group))
        elif rank > k:
            below_k.append(list(group))
        else:
            first_hits.append(1 / rank)
    return {
        "recall": recall,
        "precision": precision,
        "f1": f1,
        "group_rr": sum(first_hits) / len(groups),
        "below_k": below_k,
        "absent": absent,
    }


def run(history: dict[int, dict]) -> dict:
    """1주차 원문을 2주차 질문으로 검색하고 문항 평균 재현율로 기준 방식을 정한다.

    검색기에는 질문만 전달하며 최대 5개 후보를 보존한다. 오류가 나면 빈 검색
    결과로 바꾸지 않고 호출자에게 전달한다. 외부 AutoRAG 실행은 포함하지 않는다.
    """
    documents = history[1]["documents"]
    cases = history[2]["cases"]
    rankings = {}
    scores = {}
    recalls = {}
    for method in CHANNELS:
        rankings[method] = {}
        scores[method] = {}
        recalls[method] = {}
        for case in cases:
            case_id = case["case_id"]
            ranking = retrieve(case["question"], method, documents)
            rankings[method][case_id] = ranking
            row = score_ranking(ranking, case)
            scores[method][case_id] = row
            if "recall" in row:
                recalls[method][case_id] = row["recall"]

    baseline = choose_method(recalls)
    return {
        "rankings": rankings,
        "scores": scores,
        "mean_recall": {method: mean(row.values()) for method, row in recalls.items()},
        "channels": dict(CHANNELS),
        "baseline": baseline,
    }
