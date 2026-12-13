"""00 종합 · 로컬 임베딩 검색, 구조화된 생성, 원문 대조를 한 번에 실행한다."""

import argparse
import json
from math import hypot, isfinite
from collections.abc import Callable

from .local_models import CHAT_MODEL, EMBED_MODEL, embed_texts, generate_text
from .step_01_load_documents import load_documents


def dense_cosine(left: list[float], right: list[float]) -> float:
    """같은 길이의 벡터를 비교한다. 영벡터를 조용히 0점으로 처리하지 않는다."""
    if not left or len(left) != len(right):
        raise ValueError("같은 차원의 벡터 두 개가 필요합니다.")
    norm = hypot(*left) * hypot(*right)
    if not isfinite(norm) or norm == 0:
        raise ValueError("유한한 양의 벡터 길이가 필요합니다.")
    return sum(a * b for a, b in zip(left, right, strict=True)) / norm


def rank_dense(question: str, documents: dict[str, str], encode: Callable) -> list[tuple[str, float]]:
    """질문과 모든 원문을 같은 모델로 한 번에 인코딩해 유사도 순으로 반환한다."""
    query, *vectors = encode([question, *documents.values()])
    pairs = zip(documents, vectors, strict=True)
    ranked = [(doc, dense_cosine(query, vector)) for doc, vector in pairs]
    return sorted(ranked, key=lambda pair: (-pair[1], pair[0]))


def quote_schema(source_ids: list[str]) -> dict:
    """현재 문맥의 출처 ID만 허용하는 구조화 출력 형식을 만든다."""
    claim = {
        "type": "object",
        "properties": {"doc_id": {"type": "string", "enum": source_ids}, "quote": {"type": "string"}},
        "required": ["doc_id", "quote"], "additionalProperties": False,
    }
    return {
        "type": "object", "properties": {"evidence": {"type": "array", "items": claim}},
        "required": ["evidence"], "additionalProperties": False,
    }


def check_quotes(candidate: dict, context: dict[str, str]) -> list[dict]:
    """모든 인용의 출처·문구를 검증한다. 관련성과 완전성은 사용자가 별도로 판단한다."""
    if not isinstance(candidate, dict) or set(candidate) != {"evidence"}:
        raise ValueError("evidence 항목만 허용합니다.")
    rows = candidate["evidence"]
    if not isinstance(rows, list):
        raise ValueError("evidence가 목록이 아닙니다.")
    verified = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"doc_id", "quote"}:
            raise ValueError("인용 형식이 다릅니다.")
        doc_id, quote = row["doc_id"], row["quote"]
        if not isinstance(doc_id, str) or doc_id not in context:
            raise ValueError("검색하지 않은 출처입니다.")
        if not isinstance(quote, str) or not quote.strip() or quote not in context[doc_id]:
            raise ValueError("인용한 문구가 원문과 다릅니다.")
        if row not in verified:
            verified.append(row)
    return verified


def extraction_prompt(question: str, context: dict[str, str]) -> str:
    """별도 예시로 출력 형식을 보여 주고 실제 질문에는 검색한 규정만 제공한다."""
    return (
        "You are an extractive QA assistant. Return JSON. For each passage answering any part of the question "
        "copy the doc_id and the COMPLETE original Korean sentence into a quote. Do not translate. "
        "Exclude unrelated sentences. If no passage answers any requested fact, return an empty evidence list.\n"
        'Example input: 회의는 언제인가? {"X":"회의는 3시다."}\n'
        'Example output: {"evidence":[{"doc_id":"X","quote":"회의는 3시다."}]}\n'
        f"Passages: {json.dumps(context, ensure_ascii=False)}\nQuestion: {question}\nJSON:"
    )


def answer_with_sources(question: str, documents: dict[str, str], *, encode: Callable,
                        generate: Callable, k: int = 3) -> dict:
    """질문에 대한 발췌 답변을 만든다. 모델 호출 실패는 전파하고 잘못된 인용은 보류한다."""
    if not question.strip() or k <= 0:
        raise ValueError("질문과 양수 K가 필요합니다.")
    if not documents:
        return {"status": "no_candidates", "ranking": [], "evidence": []}
    ranking = rank_dense(question, documents, encode)[:k]
    context = {doc: documents[doc] for doc, score in ranking}
    prompt = extraction_prompt(question, context)
    raw = generate(prompt, schema=quote_schema(list(context)))
    try:
        evidence = check_quotes(json.loads(raw), context)
    except ValueError as error:
        return {"status": "invalid_output", "ranking": ranking, "evidence": [], "reason": str(error)}
    # 문구가 원문에 있어도 질문의 답인지, 다른 근거가 필요한지는 따로 채점한다.
    status = "quoted" if evidence else "abstained"
    return {"status": status, "ranking": ranking, "evidence": evidence}


def main() -> None:
    """--live를 명시하면 준비된 두 로컬 모델을 사용한다. 모델을 자동 설치하지 않는다."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", default="분실확인서의 승인자는 누구인가?")
    parser.add_argument("--live", action="store_true", help="로컬 Ollama로 검색과 생성을 실행")
    parser.add_argument("--embedding-model", default=EMBED_MODEL)
    parser.add_argument("--chat-model", default=CHAT_MODEL)
    parser.add_argument("-k", type=int, default=3)
    args = parser.parse_args()
    if not args.live:
        print("실제 모델을 사용하려면 --live를 지정하세요. 기본 실습은 rag_lab.foundations.pipeline입니다.")
        return
    try:
        result = answer_with_sources(
            args.question, load_documents(), k=args.k,
            encode=lambda texts: embed_texts(texts, model=args.embedding_model),
            generate=lambda prompt, schema: generate_text(prompt, model=args.chat_model, schema=schema),
        )
    except (RuntimeError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
