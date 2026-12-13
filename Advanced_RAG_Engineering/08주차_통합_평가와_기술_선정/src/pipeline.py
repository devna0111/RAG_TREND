"""08주차 · 수집한 답변을 채점하고 정산표 검토에 넘길 구성을 고른다."""

from statistics import mean

from rag_lab.evaluation import Case, recall_at_k
from rag_lab.weekly import load_pipeline


def score_trial(case: dict, trial: dict, documents: dict[str, str]) -> dict:
    """첫 검색과 최종 인용을 별개로 채점한다. 자료에 답이 없을 때는 보류를 평가한다."""
    searches = trial["searches"]
    if not searches:
        raise ValueError("실행 기록이 없습니다. 미실행 문항을 오답이나 보류로 처리할 수 없습니다.")
    groups, k = case["groups"], case["k"]
    first = searches[0]
    first_recall = None if "error" in first else recall_at_k(first["document_ids"], groups, k)
    failed = any("error" in event for event in searches)
    ledger = load_pipeline(7).evidence_ledger(searches, documents)
    evidence = {entry["evidence_id"]: entry["doc_id"] for entry in ledger}
    cited = []
    for citation in trial["citations"]:
        doc_id = citation["doc_id"]
        if (doc_id in documents and evidence.get(citation["evidence_id"]) == doc_id
                and documents[doc_id] == citation["text"]):
            cited.append(doc_id)

    # 한 묶음에서는 대체 원문 중 하나만 맞으면 된다. 중복 인용은 점수를 올리지 않는다.
    missing = [group for group in groups if set(group).isdisjoint(cited)]
    relevant = {doc for group in groups for doc in group}
    unrelated = sorted(set(cited) - relevant)
    invalid = len(trial["citations"]) - len(cited)
    if groups:
        passed = (trial["status"] == "answered" and not missing and not unrelated and not invalid)
    else:
        passed = trial["status"] == "abstained" and not trial["citations"]
    return {
        "first_recall": first_recall, "missing_groups": missing, "unrelated": unrelated,
        "invalid_quotes": invalid, "calls": len(searches), "failed": failed,
        "passed": bool(passed and not failed),
    }


def score_runs(cases: list[dict], trials: dict, documents: dict[str, str]) -> dict:
    """모든 구성이 같은 문항을 실제 실행했는지 확인하고 문항별 판정을 모은다."""
    expected = {case["case_id"] for case in cases}
    if not cases or len(expected) != len(cases) or set(trials) != expected:
        raise ValueError("문항 누락, 중복 또는 다른 평가 묶음이 섞였습니다.")
    variants = load_pipeline(7).VARIANTS
    results = {variant: {} for variant in variants}
    for case in cases:
        key = case["case_id"]
        if set(trials[key]) != set(variants):
            raise ValueError(f"{key}의 A~D 실행을 모두 준비하세요.")
        for variant in variants:
            results[variant][key] = score_trial(case, trials[key][variant], documents)
    return results


def summarize(scores: dict) -> dict:
    """성공 문항, 오류와 검색 호출을 합산한다. 첫 검색 평균의 유효 분모도 남긴다."""
    summary = {}
    for variant, by_case in scores.items():
        rows = list(by_case.values())
        valid = [row["first_recall"] for row in rows if row["first_recall"] is not None]
        summary[variant] = {
            "questions": len(rows),
            "passed": sum(row["passed"] for row in rows),
            "errors": sum(row["failed"] for row in rows),
            "calls": sum(row["calls"] for row in rows),
            "first_recall": mean(valid) if valid else None,
            "recall_count": len(valid),
        }
    return summary


def choose(summary: dict) -> str:
    """같은 문항에서 통과 수, 적은 오류, 적은 호출, 구성명 순으로 하나를 고른다."""
    if len({row["questions"] for row in summary.values()}) != 1:
        raise ValueError("같은 문항 수의 구성을 준비하세요.")

    def priority(variant):
        row = summary[variant]
        return (-row["passed"], row["errors"], row["calls"], variant)

    return min(summary, key=priority)


def run(history: dict[int, dict]) -> dict:
    """개발용 실행 기록에서 한 구성을 정해 통과한 답변과 검토 보류를 구분한다."""
    trials = history[7]["trials"]
    scores = score_runs(history[2]["cases"], trials, history[1]["documents"])
    summary = summarize(scores)
    selected = choose(summary)
    answers = {}
    for key, variants in trials.items():
        trial = variants[selected]
        if scores[selected][key]["passed"]:
            answers[key] = {
                "status": trial["status"],
                "citations": [{"doc_id": row["doc_id"], "text": row["text"]} for row in trial["citations"]],
            }
        else:
            answers[key] = {"status": "review", "citations": []}
    return {"selected": selected, "answers": answers, "summary": summary, "scores": scores}


def evaluate_holdout(history: dict[int, dict], cases: list[Case]) -> dict:
    """확정된 구성을 유지한 채 별도 문항을 평가한다. 개발 단계의 선택을 수정하지 않는다."""
    questions = [{"case_id": c.case_id, "question": c.question, "k": c.k} for c in cases]
    trials = load_pipeline(7).compare_routes(questions, history)
    labeled = [
        {**query, "groups": [sorted(group) for group in case.groups]}
        for query, case in zip(questions, cases, strict=True)
    ]
    scores = score_runs(labeled, trials, history[1]["documents"])
    return {"selected": history[8]["selected"], "summary": summarize(scores), "scores": scores, "trials": trials}
