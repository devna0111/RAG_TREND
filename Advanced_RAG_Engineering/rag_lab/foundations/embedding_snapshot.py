"""공개 연습 데이터 D와 Q만 벡터화한다. 질문은 검색 대상과 분리한다."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

from rag_lab import COURSE
from rag_lab.evaluation import development_cases
from .local_models import EMBED_MODEL, embed_texts
from .step_01_load_documents import load_documents

DATA = COURSE / "주제별" / "00_RAG_Foundations" / "실습" / "datasets"


def sample_texts() -> dict[str, str]:
    """질문의 정답이나 근거 ID 없이 각 원문과 질문 본문만 읽는다."""
    return {**load_documents(), **{case.case_id: case.question for case in development_cases()}}


def write_snapshot(path: Path, *, model: str) -> None:
    """D와 Q의 임베딩을 소수점 여섯 자리로 반올림해 새 JSONL 파일에 쓴다. 덮어쓰지 않는다."""
    if path.exists():
        raise FileExistsError(path)
    texts = sample_texts()
    vectors = embed_texts(list(texts.values()), model=model)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for (key, text), vector in zip(texts.items(), vectors, strict=True):
            row = {"id": key, "model": model, "sha256": sha256(text.encode()).hexdigest(),
                   "vector": [round(x, 6) for x in vector]}
            stream.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")


def load_snapshot(path: Path = DATA / "vectors.jsonl") -> tuple[dict, dict]:
    """입력 해시·차원·모델을 확인하고 (문서 벡터, 질문 벡터)를 따로 반환한다."""
    texts = sample_texts()
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError("각 행에는 문자열 ID가 필요합니다.")
        if not isinstance(row.get("model"), str) or not row["model"].strip():
            raise ValueError("임베딩 모델 이름이 필요합니다.")
        if not isinstance(row.get("vector"), list):
            raise ValueError("벡터는 숫자 목록이어야 합니다.")
    if len(rows) != len(texts) or {row["id"] for row in rows} != texts.keys():
        raise ValueError("입력의 ID가 빠졌거나 중복되었습니다.")
    vectors = {}
    for row in rows:
        key, vector = row["id"], row["vector"]
        if row.get("sha256") != sha256(texts[key].encode()).hexdigest():
            raise ValueError(f"{key} 본문이 바뀌었습니다. 같은 입력으로 다시 벡터화하세요.")
        if row["model"] != rows[0]["model"] or len(vector) != len(rows[0]["vector"]):
            raise ValueError("같은 모델과 차원을 사용해야 합니다.")
        if not any(vector) or not all(type(x) in (float, int) and isfinite(x) for x in vector):
            raise ValueError(f"{key} 벡터를 확인하세요.")
        vectors[key] = vector
    documents = {key: vectors[key] for key in load_documents()}
    questions = {key: vectors[key] for key in texts if key not in documents}
    return documents, questions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="새 JSONL 파일 경로")
    parser.add_argument("--model", default=EMBED_MODEL)
    args = parser.parse_args()
    write_snapshot(args.output, model=args.model)
