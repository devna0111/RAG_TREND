"""출장 규정으로 실험하는 오프라인 RAG 예제."""

from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
CONCEPTS = COURSE / "01_주제별_개념학습"
PROJECTS = COURSE / "02_주차별_실습개발"
EXPERIMENTS = COURSE / "03_심화실험"
