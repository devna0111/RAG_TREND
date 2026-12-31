# 00 · RAG 기초 실습 36편

[이론](../README.md)　·　[첫 따라쓰기](../따라쓰기.ipynb)　·　[입력 데이터](./datasets/README.md)　·　[전 과정](../../README.md)　·　[실험 기록지](../../../lab/실험기록.md)

한 질문을 끝까지 추적해 본다. **“국내 출장 영수증을 잃어버렸다. 필요 서류와 승인자는?”** D01에서는 서류를, D02에서는 승인자를 찾을 수 있다. 두 근거가 어느 단계에서 갈라지는지 관찰한다.

## 어디부터 시작할까

- **첫 실행**은 기존 [따라쓰기](../따라쓰기.ipynb)에서 한다. 원문이 검색 결과가 되는 과정을 한 번 보고 아래에서 궁금한 단계를 연다.
- **지금 읽는 절을 복습**하려면 [02-02 PDF](./02_Document_Parsing/02_pdf_layout.ipynb) → [02-04 OCR](./02_Document_Parsing/04_ocr.ipynb) → [03-04 문맥](./03_Chunking/04_parent_windows.ipynb) → [04-02 실제 임베딩](./04_Embedding/02_real_embeddings.ipynb) 순서를 추천한다.
- **결과부터 보고 싶다면** [11-03 통합 실습](./11_End_to_End_RAG/03_local_pipeline.ipynb)을 연다. Q03과 Q05가 모두 빈 인용을 돌려줄 때 평가가 왜 다른지 [10-02](./10_Evaluation/02_context_answer.ipynb)에서 확인한다.
- **전체 완주**는 아래 11개 묶음을 순서대로 진행한다. 하나의 노트북 안에서 예측 → 코드 실행 → 조건 변경 → `my_` 함수 작성 → 검산을 마친다. 앞 노트북의 변수나 실행 상태는 필요 없다. 학습 사본은 파일명 앞에 `연습_`을 붙여 원본과 구분한다.

## 실행 방법

[과정 폴더](../../../README.md)에서 시작한다. Windows CMD에서 `python`, Linux에서 `python3`이 Python 3.11 이상을 가리키는지 확인한다. 아래 명령은 목록 확인, 코드 열람, 한 편 실행 순이다. `--show`는 코드를 실행하지 않는다. 신뢰하는 노트북만 실행한다.

**Linux 서버**

```bash
python3 -m rag_lab.practice 00
python3 -m rag_lab.practice 00-02-02 --show
python3 -m rag_lab.practice 00-02-02
```

**Windows CMD**

```bat
python -m rag_lab.practice 00
python -m rag_lab.practice 00-02-02 --show
python -m rag_lab.practice 00-02-02
```

## 선택 환경

패키지 없이도 각 실습의 기본 경로가 동작한다. 저장된 출력 중 실제 라이브러리를 사용한 부분은 다음 환경을 준비한 경우에 재현할 수 있다. Python 3.11을 권장한다. [패키지 목록](./requirements.txt)은 00단원 전용이다. 이미 쓰는 가상환경이 있다면 경로를 조정한다.

**Linux 서버**

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r "01_주제별_개념학습/00_RAG_Foundations/실습/requirements.txt"
.venv/bin/python -m rag_lab.practice 00-06-02
```

**Windows CMD**

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r "01_주제별_개념학습\00_RAG_Foundations\실습\requirements.txt"
.venv\Scripts\python.exe -m rag_lab.practice 00-06-02
```

노트북에서는 같은 `.venv`를 커널로 선택한다. [BPE](https://huggingface.co/docs/tokenizers/quicktour), [PDF 텍스트 추출](https://pymupdf.readthedocs.io/en/latest/recipes-text.html), [Qdrant 로컬 모드](https://github.com/qdrant/qdrant-client)는 각각 01-01, 02-02, 06-02에서 직접 다룬다. OCR은 영문·숫자로 된 작은 영역의 문자 인식만 확인한다.

### 로컬 모델로 다시 실행하기

기본 경로는 [저장한 실제 응답](./datasets/responses.json)을 읽는다. 실시간 실습은 같은 컴퓨터의 Ollama에서 [임베딩](https://docs.ollama.com/api/embed)과 [채팅](https://docs.ollama.com/api/chat) 요청을 받도록 준비한 경우에만 실행한다. 기본 주소는 `127.0.0.1:11434`다. 서버의 Python에서 실행한다면 모델도 그 서버에 있어야 한다.

1. `ollama list`로 준비된 모델을 확인한다. 예제 기본값은 `bona/bge-m3-korean:latest`와 `qwen2.5:3b`다. 설치되지 않았다면 저장본 실습을 계속하거나 `--embedding-model`과 `--chat-model`로 준비된 모델을 지정한다. 자동으로 모델을 내려받지 않는다.
2. 노트북 04-03, 09-03, 11-03은 `RUN_LOCAL = True`로 직접 전환하면 각각 벡터 생성, 답변 생성, 전체 경로를 실행한다. 터미널에서는 아래의 한 줄을 실행한다.
3. `quoted`는 원문과 인용 문자열이 일치했다는 뜻이다. `invalid_output`은 형식이나 인용이 잘못된 경우다. `abstained`가 올바른 선택이었는지는 원문으로 판단한다. 서버 장애는 호출 오류로 별도 표시한다.

- Linux에서 `python3 -m rag_lab.foundations.local_rag --live "분실확인서는 누가 승인하나요?"`
- Windows CMD에서 `python -m rag_lab.foundations.local_rag --live "분실확인서는 누가 승인하나요?"`

[요청 처리](../src/local_models.py) → [검색과 인용 검증](../src/local_rag.py) 순서로 읽는다. 강의용 모델이나 라이브러리가 바뀌면 과거 출력과 일치하지 않을 수 있다.

## 전체 순서

### 01 · 언어 모델

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-01-01 | [문자 수와 토큰 수](./01_LLM_Basics/01_tokenization.ipynb) | 단어·문자·바이트·BPE |
| 00-01-02 | [다음 토큰 선택과 온도](./01_LLM_Basics/02_next_token.ipynb) | 가상 로짓과 샘플링 |
| 00-01-03 | [질문을 고정하고 근거만 바꾸기](./01_LLM_Basics/03_prompt_context.ipynb) | 근거를 한 장씩 추가 |
| 00-01-04 | [검색은 맞았지만 생성이 실패한 사례](./01_LLM_Basics/04_generation_failures.ipynb) | 실제 모델 출력 대조 |

### 02 · 문서 파싱과 OCR

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-02-01 | [절 제목과 원문 위치 보존](./02_Document_Parsing/01_text_offsets.ipynb) | 절 제목과 범위 |
| 00-02-02 | [PDF에서 좌표로 열 복원하기](./02_Document_Parsing/02_pdf_layout.ipynb) | 메모리 PDF 열 복원 |
| 00-02-03 | [표의 한 행을 검색 단위로 만들기](./02_Document_Parsing/03_csv_constraints.ipynb) | CSV의 쉼표와 중복 ID |
| 00-02-04 | [이미지의 글자 인식과 원본 대조](./02_Document_Parsing/04_ocr.ipynb) | 실제 픽셀 입력과 반례 |

### 03 · 청크와 문맥

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-03-01 | [겹침에 드는 비용](./03_Chunking/01_fixed_windows.ipynb) | 경계와 중복 비용 |
| 00-03-02 | [고정 크기, 재귀, 목차 기반 분할 비교](./03_Chunking/02_recursive_split.ipynb) | 구분자 우선순위와 상위 제목 보강 |
| 00-03-03 | [문장 유사도로 경계 찾기](./03_Chunking/03_semantic_split.ipynb) | 직전 문장과 현재 청크의 중심 벡터를 비교 기준으로 사용해 보기 |
| 00-03-04 | [앞뒤 문맥을 안전하게 복구하기](./03_Chunking/04_parent_windows.ipynb) | 같은 문서·절 조건 |

### 04 · 임베딩

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-04-01 | [같은 단어에 다른 가중치 주기](./04_Embedding/01_tfidf.ipynb) | 직접 구현과 scikit-learn |
| 00-04-02 | [직접 생성한 의미 벡터 읽기](./04_Embedding/02_real_embeddings.ipynb) | 실제 1,024차원 벡터 검색 |
| 00-04-03 | [새 모델과 기존 색인의 호환성](./04_Embedding/03_live_and_drift.ipynb) | Ollama와 색인 호환성 |

### 05 · 벡터 검색

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-05-01 | [내적·코사인·거리의 순위](./05_Vector_Search/01_metrics.ipynb) | 내적·거리·정규화 |
| 00-05-02 | [버전 필터와 후보 상한](./05_Vector_Search/02_filters.ipynb) | 지역·공포·출발일 |
| 00-05-03 | [정확 검색과 근사 검색 비교](./05_Vector_Search/03_faiss.ipynb) | Faiss Flat과 HNSW |

### 06 · 벡터 저장소

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-06-01 | [SQLite에서 색인 저장과 교체](./06_Vector_Database/01_sqlite.ipynb) | SQLite BLOB과 롤백 |
| 00-06-02 | [Qdrant에서 벡터와 출처 함께 찾기](./06_Vector_Database/02_qdrant.ipynb) | Qdrant 페이로드 필터 |
| 00-06-03 | [부분 업데이트와 오래된 문서 삭제](./06_Vector_Database/03_reindex.ipynb) | 해시·증분 갱신·삭제 |

### 07 · 하이브리드 검색

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-07-01 | [검색 전 어떤 단어를 색인할까?](./07_Hybrid_Search/01_inverted_index.ipynb) | 단어 사전과 BM25 |
| 00-07-02 | [두 검색기의 후보가 겹치는 순간](./07_Hybrid_Search/02_rank_fusion.ipynb) | RRF 점수 기여도 |
| 00-07-03 | [후보 수와 최종 문맥 수 분리하기](./07_Hybrid_Search/03_candidate_budget.ipynb) | 후보 폭과 최종 K |

### 08 · 재정렬

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-08-01 | [후보에 없으면 순위를 올릴 수 없다](./08_Reranking/01_rerank_pool.ipynb) | 후보 손실 원인 분리 |
| 00-08-02 | [질문과 원문의 특징으로 순위 학습하기](./08_Reranking/02_learned_ranker.ipynb) | 질문 단위 분할과 순위 학습 |
| 00-08-03 | [비슷한 근거가 지면을 차지할 때](./08_Reranking/03_mmr.ipynb) | MMR과 중복 억제 |

### 09 · 생성 및 인용

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-09-01 | [출력 공간을 남기는 문맥 구성](./09_Generation/01_context_budget.ipynb) | 입력·출력 예산 |
| 00-09-02 | [형식과 인용의 진실성 검사](./09_Generation/02_schema_citations.ipynb) | 인용과 원문 일치 검사 |
| 00-09-03 | [실제 생성 응답을 재생하고 다시 호출하기](./09_Generation/03_local_generation.ipynb) | 프롬프트 해시 및 실제 모델 |

### 10 · 검색과 생성 평가

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-10-01 | [재현율이 같은 두 검색 결과](./10_Evaluation/01_rank_metrics.ipynb) | Precision·Recall·RR·nDCG |
| 00-10-02 | [잘 인용된 불완전한 답변](./10_Evaluation/02_context_answer.ipynb) | 부분 답변과 보류 |
| 00-10-03 | [문항별로 두 검색기를 비교하기](./10_Evaluation/03_paired_comparison.ipynb) | 질문별 변화와 민감도 |

### 11 · 통합 RAG

| 실습 번호 | 노트북 | 실험할 내용 |
|---|---|---|
| 00-11-01 | [한 질문을 끝까지 추적하는 실행 기록](./11_End_to_End_RAG/01_offline_trace.ipynb) | 중간값이 보이는 파이프라인 |
| 00-11-02 | [잘못된 응답과 장애 주입하기](./11_End_to_End_RAG/02_fault_injection.ipynb) | 시간 초과·변조·미검색 인용 |
| 00-11-03 | [실제 임베딩부터 근거가 있는 발췌 답변까지](./11_End_to_End_RAG/03_local_pipeline.ipynb) | 저장 결과 재생과 실시간 실행 |

## 마무리

Q02를 한 번 더 검색하고 후보, 실제 전달한 문맥, 답변에 인용한 문장까지 기록한다. Q05에서는 ‘7일’을 택시비 한도로 잘못 쓰지 않는지 본다. [01 온톨로지 실습](../../01_Ontology/실습/README.md)에서 서류·승인자·지급 담당을 분리한다.
