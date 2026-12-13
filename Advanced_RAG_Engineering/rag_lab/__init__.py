"""출장 규정으로 실험하는 오프라인 RAG 예제."""

from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
CONCEPTS = COURSE / "01_주제별_개념학습"
PROJECTS = COURSE / "02_주차별_실습개발"
EXPERIMENTS = COURSE / "03_심화실험"

# import와 python -m이 모두 각 단원의 원본을 읽는다. 00은 foundations 하위 패키지로 분리한다.
# 학습자가 만든 연습 폴더가 같은 이름의 모듈을 가리지 않도록 교재 폴더만 등록한다.
__path__.extend(
    str(CONCEPTS / chapter / "src")
    for chapter in (
        "01_Ontology",
        "02_Knowledge_Graph",
        "03_Hybrid_RAG",
        "04_GraphRAG",
        "05_AutoRAG",
        "06_Adaptive_RAG",
        "07_Corrective_RAG",
        "08_Self_RAG",
        "09_Agentic_RAG",
        "10_Multimodal_RAG",
        "11_RAG_Evaluation",
        "12_Integrated_RAG",
    )
)
