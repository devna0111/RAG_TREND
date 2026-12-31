# 00단원 Python 코드

[이론](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 36편](../실습/README.md)　·　[이 단원의 실행 파일](../run.py)

## 지금 공부하는 문서 로딩과 청크 분할

| 순서 | 먼저 열 파일 | 실행하면서 볼 부분 |
|---|---|---|
| 1. 검색할 원문 읽기 | [inspect_documents.py](./inspect_documents.py) → [step_01_load_documents.py](./step_01_load_documents.py) | `load_documents()`가 D01~D06만 고르고 질문과 정답을 제외하는 과정 |
| 2. 별책 한 권 나누기 | [inspect_chunks.py](./inspect_chunks.py) → [step_02_chunk_documents.py](./step_02_chunk_documents.py) | `chunk_document()`에 넣은 크기와 겹침이 `start`, `end`에 미치는 영향 |
| 3. 세 방식 비교하기 | [03-02 노트북](../실습/03_Chunking/02_recursive_split.ipynb) → [structured_chunking.py](./structured_chunking.py) | `split_by_priority()`의 재귀 종료 조건과 `iter_sections()`가 남기는 제목 경로 |
| 4. 검색 입력과 원문 대조 | [Chunk.embedding_text](./step_02_chunk_documents.py) → [step_04_vector_search.py](./step_04_vector_search.py) | 검색 입력 앞에 제목이 붙어도 원문 인용 위치가 바뀌지 않는 이유 |
| 5. 부모 절과 청크 연결 | [03-04 노트북 5절](../실습/03_Chunking/04_parent_windows.ipynb) → [Section](./step_02_chunk_documents.py) → [build_section_index()](./structured_chunking.py) | 청크를 만들 때 부모 ID를 기록하고 `sections_by_id[chunk.section_id]`로 부모를 찾는 과정 |
| 6. 같은 절의 이웃 조회 | [03-04 노트북 7~8절](../실습/03_Chunking/04_parent_windows.ipynb) → [build_chunk_lookup()과 get_neighbor_chunks()](./structured_chunking.py) | 절 안에서 ID를 먼저 만든 뒤 앞뒤 조각을 연결하고, 검색된 ID 하나로 주변 문장을 읽는 과정 |
| 7. 중심 벡터로 나누기 | [03-03 노트북 5~6절](../실습/03_Chunking/03_semantic_split.ipynb) → [segment_by_centroid()](./semantic_chunking.py) | 비교한 뒤에 누적합과 문장 수를 갱신하는 이유와 새 청크가 시작될 때의 값 |

[별책 원문](../실습/datasets/manual.txt)에서 ‘해당 서류’를 찾는다. 고정 크기와 재귀 분할에서 그 앞의 서류명이 같은 조각에 남는지 확인한다. 목차를 붙인 경우에는 `text`와 `embedding_text`를 따로 출력해 비교한다.

## 질문부터 인용까지

[파이프라인](./pipeline.py)의 `run_pipeline()`에서 시작한다. 질문과 청크의 벡터를 만드는 ③은 ④에서 호출한다.

| 단계 | 구현 | 다음 단계로 전달할 값 |
|---|---|---|
| ① | [원문 로딩](./step_01_load_documents.py) | 문서 ID별 원문 |
| ② | [청크 분할](./step_02_chunk_documents.py) | 본문과 인용 위치를 가진 `Chunk` 목록 |
| ③ | [임베딩](./step_03_embedding.py) | 연속한 두 글자의 등장 횟수 |
| ④ | [벡터 검색](./step_04_vector_search.py) | 청크와 코사인 유사도 |
| ⑤ | [재순위화](./step_05_reranking.py) | 질문의 단어까지 반영한 순위 |
| ⑥ | [인용 조립](./step_06_generation.py) | 원문 ID, 인용 범위와 문장 |

실제 모델을 사용한 예시는 [저장 벡터 읽기](./embedding_snapshot.py), [로컬 호출](./local_models.py), [검색과 생성 및 인용 검사](./local_rag.py)에서 확인한다. [재실행 안내](../실습/README.md#로컬-모델로-다시-실행하기)를 읽고 원하는 경우에만 모델 호출을 켠다.

## 어디에 코드를 작성할까

- 직접 풀어 볼 함수는 [따라쓰기](../따라쓰기.ipynb)와 [실습 노트북](../실습/README.md)의 `my_` 셀에 작성한다.
- 실제 동작을 바꿔 볼 때는 이 폴더의 `.py` 파일을 수정한다. 노트북에서 가져온 모듈을 다시 읽으려면 커널을 재시작한다. 노트북 셀 안에 직접 정의한 예제 함수는 셀에서 수정한다.
- `rag_lab.foundations`는 [이 폴더를 모듈 경로로 등록](../../../rag_lab/foundations/__init__.py)한다. 다른 단원과 주차별 프로젝트도 같은 파일을 가져오므로 변경 뒤에는 [회귀 테스트](../../README.md#복습과-테스트)를 실행한다.
