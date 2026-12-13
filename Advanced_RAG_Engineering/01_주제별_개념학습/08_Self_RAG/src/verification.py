"""08 · 구조화된 주장에 인용이 있고 그 출처가 주장을 지지하는지 검사한다."""

from rag_lab.ontology import FACTS, Fact


def verify_fact(claim: Fact, document_ids: list[str]) -> str:
    """검색 범위와 사람의 원문 주석을 순서대로 검사한다. 조건도 일치해야 한다."""
    if not claim.doc_id:
        return "missing_citation"
    if claim.doc_id not in document_ids:
        return "not_retrieved"
    if claim not in FACTS:
        return "unsupported"
    return "supported"


def cite_verified(claims: list[Fact], document_ids: list[str], documents: dict[str, str]) -> list[dict]:
    """확인한 주장만 조건을 포함한 원문으로 인용한다. 근거가 바뀌면 다시 검토한다."""
    citations = []
    for claim in claims:
        if verify_fact(claim, document_ids) != "supported":
            continue
        text = documents[claim.doc_id]
        if claim.value not in text or claim.condition not in text:
            raise ValueError(f"{claim.doc_id}의 원문과 주석을 다시 대조하세요.")
        citations.append({"text": text, "source_ids": [claim.doc_id]})
    return citations


def main() -> None:
    """네 가지 주장에 대해 인용 누락과 근거 불일치를 구분한다."""
    context = ["D01", "D06", "D03"]
    draft = [
        Fact("국내 영수증 분실", "제출 필요", "분실확인서", "D01"),
        Fact("분실확인서", "승인자", "재무팀", "D06"),
        Fact("국내 출장비 정산", "신청 기한", "복귀 후 7일 이내", "D03"),
        Fact("택시비", "하루 한도", "48000원", ""),
    ]
    for claim in draft:
        print(claim.value, verify_fact(claim, context))


if __name__ == "__main__":
    main()
