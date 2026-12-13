"""명시적으로 요청했을 때만 이 컴퓨터의 Ollama에 질문과 가상 규정을 전달한다."""

import json
from math import isfinite
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener

# 실습 데이터는 루프백에서만 사용한다. 기본 모드에서는 연결을 시도하지 않는다.
LOCAL_API = "http://127.0.0.1:11434/api"
EMBED_MODEL = "bona/bge-m3-korean:latest"
CHAT_MODEL = "qwen2.5:3b"


def _post(endpoint: str, body: dict) -> dict:
    request = Request(
        f"{LOCAL_API}/{endpoint}", data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with build_opener(ProxyHandler({})).open(request, timeout=120) as response:
            result = json.load(response)
    except (URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Ollama {endpoint} 요청 실패. 서버와 모델 이름을 확인하세요. {error}") from error
    if not isinstance(result, dict) or "error" in result:
        raise ValueError(f"예상하지 못한 {endpoint} 응답입니다.")
    return result


def embed_texts(texts: list[str], *, model: str = EMBED_MODEL) -> list[list[float]]:
    """텍스트 순서대로 실수 벡터를 반환한다. 차원, 유한성 또는 개수가 다르면 중단한다."""
    if not texts or any(not text.strip() for text in texts):
        raise ValueError("공백이 아닌 입력이 한 개 이상 필요합니다.")
    result = _post("embed", {"model": model, "input": texts, "truncate": False})
    vectors = result.get("embeddings")
    if not isinstance(vectors, list) or len(vectors) != len(texts):
        raise ValueError("텍스트와 벡터 개수가 다릅니다.")
    for row in vectors:
        if not isinstance(row, list) or not row or len(row) != len(vectors[0]):
            raise ValueError("임베딩 차원이 일정하지 않습니다.")
        if not all(type(x) in (float, int) and isfinite(x) for x in row):
            raise ValueError("벡터에 숫자로 해석할 수 없는 값이 있습니다.")
    return vectors


def generate_text(prompt: str, *, model: str = CHAT_MODEL, schema: dict | None = None,
                  temperature: float = 0.0, limit: int = 256) -> str:
    """로컬 모델의 완성된 응답을 반환한다. limit은 최대 생성 토큰 수다."""
    if not prompt.strip() or limit <= 0 or temperature < 0:
        raise ValueError("질문과 생성 조건을 확인하세요.")
    body = {
        "model": model, "stream": False,
        "messages": [{"role": "user", "content": prompt}],
        "options": {"temperature": temperature, "num_predict": limit, "seed": 17},
    }
    if schema is not None:
        body["format"] = schema
    result = _post("chat", body)
    if result.get("done") is not True or result.get("done_reason") == "length":
        raise ValueError("응답이 완성되지 않았습니다. 생성 예산을 확인하세요.")
    message = result.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise ValueError("모델이 답변을 반환하지 않았습니다.")
    return content.strip()
