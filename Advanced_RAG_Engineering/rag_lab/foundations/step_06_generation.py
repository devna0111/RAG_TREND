"""검색 결과를 인용문으로 조립한다. 각 문장의 관련성은 사람이 판단한다."""

from .step_02_chunk_documents import Chunk


def quote_evidence(chunks: list[Chunk]) -> str:
    """원문 위치와 문구를 그대로 표시한다. 빈 결과는 보류한다."""
    if not chunks:
        return "근거를 찾지 못해 답변을 보류합니다."
    lines = []
    for chunk in chunks:
        citation = f"[{chunk.doc_id} {chunk.start}:{chunk.end}]"
        lines.append(f"{citation} {chunk.text}")
    return "\n".join(lines)


def build_prompt(question: str, chunks: list[Chunk]) -> str:
    """모델에 전달할 질문과 근거를 구분한다. 네트워크 요청은 보내지 않는다."""
    context = quote_evidence(chunks)
    return (
        "규정에서 확인한 사실마다 원문 ID를 붙이세요.\n"
        "확인할 수 없는 항목은 따로 밝혀 주세요.\n"
        f"\n[질문]\n{question}\n\n[규정]\n{context}"
    )
