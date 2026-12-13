"""00단원 src에 있는 구현을 기존 rag_lab.foundations 이름으로 제공한다."""

from rag_lab import CONCEPTS

CHAPTER = CONCEPTS / "00_RAG_Foundations"

# 실습 코드와 수업에서 읽는 원본을 한 곳에 두고 기존 import와 -m 실행 경로를 유지한다.
__path__ = [str(CHAPTER / "src")]
