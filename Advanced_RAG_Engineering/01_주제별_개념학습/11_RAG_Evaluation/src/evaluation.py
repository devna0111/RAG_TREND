"""11 · 개발 질문을 검색 문서와 분리하고, 근거와 보류를 따로 채점한다."""

from dataclasses import dataclass
from pathlib import Path

from rag_lab import COURSE, PROJECTS


@dataclass(frozen=True)
class Case:
    """평가 입력과 필수 근거 묶음. 검색기는 question만 받는다."""

    case_id: str
    question: str
    groups: tuple[frozenset[str], ...]
    k: int


def _rows(path: Path, prefix: str, column_count: int):
    for line in path.read_text(encoding="utf-8").splitlines():
        columns = [item.strip() for item in line.strip("|").split("|")]
        if line.startswith(f"| {prefix}") and len(columns) == column_count:
            yield columns


def _case(key: str, kind: str, question: str, sources: str) -> Case:
    required = [] if sources == "없음" else sources.split(", ")
    groups = tuple(frozenset([doc]) for doc in required)
    return Case(key, question, groups, 5 if kind == "전체 비교" else 3)


def development_cases() -> list[Case]:
    """반복 사용 가능한 Q 표에서 질문과 근거를 분리한다."""
    rows = _rows(COURSE / "학습계획.md", "Q", 5)
    return [_case(key, kind, query, sources) for key, kind, query, answer, sources in rows]


def final_cases() -> list[Case]:
    """설정 확정 후 명시적으로 요청한 경우에만 실습서 08의 T 표 두 개를 연결한다."""
    path = PROJECTS / "08주차_통합_평가와_기술_선정" / "README.md"
    rows = list(_rows(path, "T", 3))
    labels = {key: label for key, label, _ in rows if label.startswith("D") or label == "없음"}
    cases = [_case(key, kind, query, labels[key]) for key, kind, query in rows
             if not kind.startswith("D") and kind != "없음"]
    if len(cases) != 10 or len(labels) != 10:
        raise ValueError("실습서 08의 평가 표 형식과 문항 수를 확인하세요.")
    return cases


def recall_at_k(ranking: list[str], groups, k: int) -> float | None:
    """상위 K에서 하나 이상 적중한 필수 묶음의 비율을 구한다. 근거 없음은 제외한다."""
    if k < 1 or any(not group for group in groups):
        raise ValueError("K는 양수이고 각 필수 묶음은 비어 있지 않아야 합니다.")
    if not groups:
        return None
    found = set(ranking[:k])
    hits = sum(bool(found.intersection(group)) for group in groups)
    return hits / len(groups)


def precision_at_k(ranking: list[str], relevant: set[str], k: int) -> float:
    """관련 원문 수를 K로 나눈다. 중복 결과와 빈자리는 추가 적중으로 세지 않는다."""
    if k < 1:
        raise ValueError("K는 양수여야 합니다.")
    return len(set(ranking[:k]) & relevant) / k


def abstention_score(status: str, groups) -> bool | None:
    """정답 근거가 없는 문항만 채점한다. 검색 오류는 성공으로 세지 않는다."""
    if groups:
        return None
    return status == "abstained"


def main() -> None:
    """검색 개수에 따른 정밀도와 재현율을 비교하고 보류와 장애를 따로 채점한다."""
    result = ["D01", "D04", "D02"]
    for k in (2, 3):
        precision = precision_at_k(result, {"D01", "D02"}, k)
        recall = recall_at_k(result, [{"D01"}, {"D02"}], k)
        print(f"K={k}  Precision={precision:.2f}  Recall={recall:.2f}")
    print("근거 없음", [(s, abstention_score(s, [])) for s in ("abstained", "error")])


if __name__ == "__main__":
    main()
