"""문자 두 개씩의 등장 횟수를 좌표로 쓰는 희소 벡터."""

from collections import Counter


def embed(text: str) -> Counter[str]:
    """공백을 빼고 인접한 두 글자씩 센다. 한 글자 이하는 빈 벡터다."""
    compact = "".join(text.lower().split())
    pairs = (compact[i:i + 2] for i in range(len(compact) - 1))
    return Counter(pairs)
