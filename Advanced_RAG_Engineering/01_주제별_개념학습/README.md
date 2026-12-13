# 01 · 주제별 개념학습

[과정 홈](../README.md)　·　[00~12단원 Python 원본](#주제별-코드)　·　[학습 노트](../lab/README.md)　·　[심화실험](../03_심화실험/README.md)

처음에는 [00 기초 설명](./00_RAG_Foundations/README.md)을 읽고 [00 따라쓰기](./00_RAG_Foundations/따라쓰기.ipynb)를 여세요. 첫 목표는 **영수증 분실 규정은 찾았는데 승인자가 빠진 이유**를 검색 순위에서 찾아내는 것입니다.

[단원별 실습 96편](#단원별-실습-96편)　·　[주차별 프로젝트 60편](../02_주차별_실습개발/README.md)　·　[터미널 실행](#터미널에서-시작하기)　·　[선택 패키지](#선택-패키지)　·　[기존 따라쓰기 14편과 Python 파일](#주제별-코드)

**실행기 선택**　기술별로 골라 풀 때는 `rag_lab.practice`를 사용합니다. 이전 주차의 결과를 이어받는 프로젝트에는 `rag_lab.weekly`를 사용합니다. 예를 들어 `01-01`은 전자에서는 온톨로지 유형 검사, 후자에서는 규정 원문과 관계표를 읽는 노트북입니다.

## 노트북으로 따라가기

1. 저장소 전체를 열고 해당 단원의 `따라쓰기.ipynb`를 선택합니다. 노트북 안에 실행 결과가 저장돼 있어 읽을 때는 설치가 필요 없습니다.
2. 실행하려면 VS Code의 Jupyter 또는 JupyterLab에서 Python 3.11 이상 커널을 선택합니다. 맨 위 준비 셀부터 `Shift+Enter`로 한 셀씩 실행합니다.
3. 참고 함수를 읽고 **✍ 직접 작성하기** 셀에서 `# def my_...`의 주석을 풀고 본문을 입력합니다. 예제 함수는 그대로 둡니다. 바로 아래 검사 셀에서 `통과`가 나오는지 확인합니다. `작성 전`은 아직 내 함수를 실행하지 않았다는 뜻입니다.
4. 같은 코드를 다른 입력으로 실행합니다. 잘못된 결과가 나오면 예상과 처음 달라진 단계부터 살펴보세요. [기록지](../lab/실험기록.md)에 질문, 실제 원문 ID, 바꾼 조건과 결과를 남깁니다.

예제 전체를 처음부터 다시 실행하려면 커널을 재시작하고 모든 셀을 실행하세요. 연습 칸이 비어 있어도 나머지 실습은 진행됩니다. 원본과 내 코드를 분리하려면 같은 폴더에 `연습_`으로 시작하는 이름으로 사본을 저장하세요. `.py`를 바꿨을 때는 커널을 재시작하세요. 노트북에 직접 적힌 함수는 셀에 보이는 코드로 실행됩니다.

## 단원별 실습 96편

**00**은 11개 주제에 3~4편씩 있습니다. **01~12**는 각 5편입니다. 첫 편에서 핵심 원리를 구현하고, 두 번째에서 라이브러리나 실제 데이터를 다룹니다. 세 번째는 한 조건을 바꿔 비교하고 네 번째는 실패를 재현합니다. 마지막에는 여러 단계를 연결합니다. 각 노트북을 독립적으로 실행할 수 있습니다.

| 실습 목록 | 터미널 번호 | 마지막에 설명할 수 있어야 하는 것 |
|---|---|---|
| [00 RAG 기초](./00_RAG_Foundations/실습/README.md) | `00-01-01` ~ `00-11-03` | 파싱에서 인용까지 어느 단계에서 승인자가 사라졌을까? |
| [01 온톨로지](./01_Ontology/실습/README.md) | `01-01` ~ `01-05` | 승인 관계를 지급 담당에 연결하면 어떤 검사가 잡아낼까? |
| [02 지식그래프](./02_Knowledge_Graph/실습/README.md) | `02-01` ~ `02-05` | 규정이 바뀌면 어떤 답변의 근거 경로를 다시 계산할까? |
| [03 Hybrid RAG](./03_Hybrid_RAG/실습/README.md) | `03-01` ~ `03-05` | 두 순위를 합치는 것만으로 찾지 못한 문서를 어떻게 찾을까? |
| [04 GraphRAG](./04_GraphRAG/실습/README.md) | `04-01` ~ `04-05` | 보고서에서 개별 관계의 원문까지 어떤 ID로 찾아갈까? |
| [05 AutoRAG](./05_AutoRAG/실습/README.md) | `05-01` ~ `05-05` | 지표를 바꾸면 어떤 설정이 선택되고 실패한 시행을 어떻게 다룰까? |
| [06 Adaptive RAG](./06_Adaptive_RAG/실습/README.md) | `06-01` ~ `06-05` | 분류가 틀렸을 때 경로 선택의 비용은 얼마나 늘어날까? |
| [07 Corrective RAG](./07_Corrective_RAG/실습/README.md) | `07-01` ~ `07-05` | 남은 호출 횟수 안에서 빠진 관계를 어떻게 보충할까? |
| [08 Self-RAG](./08_Self_RAG/실습/README.md) | `08-01` ~ `08-05` | 인용이 있어도 원문이 지지하지 않는 주장은 무엇일까? |
| [09 Agentic RAG](./09_Agentic_RAG/실습/README.md) | `09-01` ~ `09-05` | 도구를 병렬로 호출하다 하나만 실패하면 무엇을 다시 시도할까? |
| [10 Multimodal RAG](./10_Multimodal_RAG/실습/README.md) | `10-01` ~ `10-05` | 원본 PDF의 어느 셀에서 잘못된 금액을 가져왔을까? |
| [11 RAG 평가](./11_RAG_Evaluation/실습/README.md) | `11-01` ~ `11-05` | 같은 질문에서 기능을 하나씩 끄면 누락과 비용이 어떻게 달라질까? |
| [12 통합 RAG](./12_Integrated_RAG/실습/README.md) | `12-01` ~ `12-05` | 중단된 조회를 이어갈 때 중복 실행과 원문 버전 혼합을 어떻게 막을까? |

## 터미널에서 시작하기

### 단원 폴더에서 바로 실행하기

00~12단원 중 공부할 폴더를 열고 [코드 읽는 순서](#주제별-코드)를 보며 기본 예제를 실행하세요. [01 온톨로지](./01_Ontology/)라면 [run.py](./01_Ontology/run.py)가 [src/ontology.py](./01_Ontology/src/ontology.py)의 `main()`을 호출합니다. 출력에서 `재무팀`과 `해외사업팀장`이 각각 어느 검사에서 걸리는지 살펴보세요.

- Linux 서버에서 `python3 run.py`
- Windows CMD에서 `python run.py`

[00단원](./00_RAG_Foundations/src/README.md)은 기본으로 원문을 읽습니다. `run.py` 뒤에 `chunks`, `compare`, `search`를 붙여 다른 실습도 선택할 수 있습니다.

### 과정 폴더에서 노트북과 모듈 실행하기

저장소 최상위에서 **사용 중인 환경의 명령만** 한 줄씩 실행하세요. 이미 `Advanced_RAG_Engineering`에 있다면 `cd` 줄을 건너뜁니다. 이후 명령도 이 폴더에서 실행합니다.

기본 예제와 테스트는 Python 3.11 이상의 표준 라이브러리만 사용합니다. `--version`으로 확인한 버전이 낮으면 이후 예제의 실행 명령을 설치된 버전에 맞추세요. 예를 들어 Linux에서는 `python3.11`, Windows에 Python 런처가 있다면 `py -3.11`을 쓸 수 있습니다.

**Linux 서버**

```bash
cd Advanced_RAG_Engineering
python3 --version
python3 -m rag_lab.practice 00
python3 -m rag_lab.practice 00-02-02 --show
python3 -m rag_lab.practice 00-02-02
python3 -m rag_lab.foundations.pipeline "분실확인서 승인자" -k 2
```

**Windows CMD**

```bat
cd Advanced_RAG_Engineering
python --version
python -m rag_lab.practice 00
python -m rag_lab.practice 00-02-02 --show
python -m rag_lab.practice 00-02-02
python -m rag_lab.foundations.pipeline "분실확인서 승인자" -k 2
```

[실행기](../rag_lab/practice.py)는 번호를 생략하면 전체 목록을, `00`처럼 단원만 주면 그 단원의 목록을 출력합니다. `00-02-02`는 00단원 두 번째 묶음의 두 번째 실습입니다. `--show`로 설명과 소스를 먼저 읽고, 옵션을 빼면 노트북 코드를 위에서부터 실행합니다. 실행 결과를 파일에 덮어쓰지 않습니다. 신뢰하는 코드만 실행하세요.

**마지막 명령의 공통 출력**

```text
[D02 0:20] 분실확인서는 소속 부서장이 승인한다.
[D01 0:31] 국내 출장 영수증을 분실한 직원은 분실확인서를 제출한다.
```

`0:20`은 원문에서 0번째 글자부터 20번째 글자 직전까지라는 뜻입니다. 같은 질문에 청크 크기와 겹침만 바꿔 어느 조건이 잘리는지 비교하세요.

**Linux 서버**

```bash
python3 -m rag_lab.foundations.pipeline "분실확인서 승인자" --size 18 --overlap 6 -k 2
python3 -m rag_lab.ontology
python3 -m rag_lab.knowledge_graph
```

**Windows CMD**

```bat
python -m rag_lab.foundations.pipeline "분실확인서 승인자" --size 18 --overlap 6 -k 2
python -m rag_lab.ontology
python -m rag_lab.knowledge_graph
```

다른 단원도 같은 방식으로 실행합니다. 예를 들어 `hybrid.py`는 Linux에서 `python3 -m rag_lab.hybrid`, CMD에서 `python -m rag_lab.hybrid`입니다. 패키지 경로를 찾지 못하면 현재 폴더에 `rag_lab`과 `학습계획.md`가 함께 있는지 확인하세요.

## 선택 패키지

실제 PDF 파싱·OCR, Faiss, Qdrant, RDF, 그래프 분석, 분류기 학습 등까지 해 보려면 Python 3.11 가상환경에 [통합 패키지 목록](../requirements-practice.txt)을 설치하세요. 노트북에서는 이 가상환경을 커널로 선택합니다. 특정 주제만 실습한다면 해당 실습 목록에 필요한 패키지만 설치해도 됩니다.

**Linux 서버**

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-practice.txt
.venv/bin/python -m rag_lab.practice 00-06-02
```

**Windows CMD**

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-practice.txt
.venv\Scripts\python.exe -m rag_lab.practice 00-06-02
```

이 목록은 실습 노트북용입니다. GraphRAG의 전체 인덱싱과 AutoRAG Legacy의 새 시행에는 [별도 환경](../학습계획.md#준비와-진행-방법)이 필요합니다.

## 주제별 코드

단원 이름을 누르면 `src/README.md`에서 코드를 읽는 순서와 실습 결과를 확인할 수 있습니다. 파일 이름을 누르면 Python 원본이 열립니다. 노트북의 `my_` 셀에서 먼저 연습하고, 다른 단원과 주차별 프로젝트에도 반영하려면 `src/`의 구현을 수정하세요.

[rag_lab의 모듈 경로](../rag_lab/__init__.py)가 01~12단원의 `src/`를 연결합니다. 예를 들어 `from rag_lab.agent import run_agent`와 [09단원 실행기](./09_Agentic_RAG/run.py)는 같은 [agent.py](./09_Agentic_RAG/src/agent.py)를 사용합니다. 00단원은 [rag_lab.foundations](../rag_lab/foundations/__init__.py)로 연결합니다. 원본을 수정한 뒤에는 커널을 재시작하고 [회귀 테스트](#복습과-테스트)를 실행하세요.

| 단원별 코드 안내 | 따라 쓰고 바꿔 볼 부분 | Python 원본 |
|---|---|---|
| [00 RAG 기초](./00_RAG_Foundations/src/README.md) | [두 글자씩 세고 인용 위치 복원하기](./00_RAG_Foundations/따라쓰기.ipynb) | [pipeline.py](./00_RAG_Foundations/src/pipeline.py) |
| [01 온톨로지](./01_Ontology/src/README.md) | [승인자와 지급 담당의 유형 검사](./01_Ontology/따라쓰기.ipynb) | [ontology.py](./01_Ontology/src/ontology.py) |
| [02 지식그래프](./02_Knowledge_Graph/src/README.md) | [서류 별칭과 개정일 전후 비교](./02_Knowledge_Graph/따라쓰기.ipynb) | [knowledge_graph.py](./02_Knowledge_Graph/src/knowledge_graph.py) |
| [03 Hybrid RAG](./03_Hybrid_RAG/src/README.md) | [BM25와 문자 벡터 순위를 RRF로 결합](./03_Hybrid_RAG/따라쓰기.ipynb) | [hybrid.py](./03_Hybrid_RAG/src/hybrid.py) |
| [04 GraphRAG](./04_GraphRAG/src/README.md) | [이웃 문서 확장과 지역별 근거 모으기](./04_GraphRAG/따라쓰기.ipynb) | [graph_search.py](./04_GraphRAG/src/graph_search.py) |
| [05 AutoRAG](./05_AutoRAG/src/README.md) | [네 가지 설정의 점수와 동점 처리](./05_AutoRAG/따라쓰기.ipynb) | [tuning.py](./05_AutoRAG/src/tuning.py) |
| [06 Adaptive RAG](./06_Adaptive_RAG/src/README.md) | [질문에서 첫 경로 선택하기](./06_Adaptive_RAG/따라쓰기.ipynb) | [routing.py](./06_Adaptive_RAG/src/routing.py) |
| [07 Corrective RAG](./07_Corrective_RAG/src/README.md) | [누락된 승인자만 재검색](./07_Corrective_RAG/따라쓰기.ipynb) | [correction.py](./07_Corrective_RAG/src/correction.py) |
| [08 Self-RAG](./08_Self_RAG/src/README.md) | [출처 유무와 주장 지지 여부 구별](./08_Self_RAG/따라쓰기.ipynb) | [verification.py](./08_Self_RAG/src/verification.py) |
| [09 Agentic RAG](./09_Agentic_RAG/src/README.md) | [중복, 시간 초과, 예산 소진에서 멈추기](./09_Agentic_RAG/따라쓰기.ipynb) | [agent.py](./09_Agentic_RAG/src/agent.py) |
| [10 Multimodal RAG](./10_Multimodal_RAG/src/README.md) | [표의 각주, 셀 위치, 금액 단위 확인](./10_Multimodal_RAG/따라쓰기.ipynb) | [tables.py](./10_Multimodal_RAG/src/tables.py) · [table_layout.py](./10_Multimodal_RAG/src/table_layout.py) |
| [11 RAG 평가](./11_RAG_Evaluation/src/README.md) | [검색 재현율과 인용, 보류 분리](./11_RAG_Evaluation/따라쓰기.ipynb) | [evaluation.py](./11_RAG_Evaluation/src/evaluation.py) |
| [12 통합 RAG](./12_Integrated_RAG/src/README.md) | [같은 질문으로 A~D 비교](./12_Integrated_RAG/따라쓰기.ipynb) | [integrated.py](./12_Integrated_RAG/src/integrated.py) |
| 선택 · Univer 응용 4주 | [정산표 조회, 검산, 변경 제안과 사본 확인](../02_주차별_실습개발/09주차_Univer_아키텍처와_문서_모델/따라쓰기.ipynb) | [workbook.py](../rag_lab/workbook.py) |

### 00에서 처음 30분

| 시간 | 읽을 코드 | 직접 해 볼 일 |
|---|---|---|
| 0~10분 | [① 원문 읽기](./00_RAG_Foundations/src/step_01_load_documents.py) → [② 청크 자르기](./00_RAG_Foundations/src/step_02_chunk_documents.py) | D01을 18글자씩 나눈 후 두 번째 조각만 보고 어떤 조건을 잃었는지 적습니다. |
| 10~20분 | [③ 벡터 만들기](./00_RAG_Foundations/src/step_03_embedding.py) → [④ 유사도 검색](./00_RAG_Foundations/src/step_04_vector_search.py) | `my_embed`를 작성하고 Q02에서 D02가 몇 위인지 확인합니다. |
| 20~30분 | [⑤ 재정렬](./00_RAG_Foundations/src/step_05_reranking.py) → [⑥ 인용과 프롬프트](./00_RAG_Foundations/src/step_06_generation.py) | `my_quote_evidence`를 작성합니다. 재정렬과 새 검색 중 어느 쪽에서 D02가 나타났는지 확인합니다. |

## 실습 범위와 데이터

- [공통 자료](../학습계획.md#공통-실습-자료)에서 D01~D06만 검색합니다. Q는 연습과 평가에 씁니다. [개정 규정 V](../03_심화실험/개정규정.jsonl)와 [표 자료](./10_Multimodal_RAG/표자료.md)는 각각 다른 실험입니다.
- 00 따라쓰기는 문자 빈도 벡터로 검색해서 인용과 프롬프트를 만듭니다. 추가 실습은 [미리 생성한 임베딩과 모델 응답](./00_RAG_Foundations/실습/datasets/README.md)으로 실제 검색 순위와 인용을 재현합니다. 기본 실행에는 모델과 API 키가 필요 없습니다. [로컬 모델 실습](./00_RAG_Foundations/실습/README.md#로컬-모델로-다시-실행하기)에서 직접 전환한 경우에만 Ollama를 호출합니다.
- 04는 사람이 정리한 관계를 탐색하고 05는 작은 후보 목록을 직접 평가합니다. [참고 소스](../../README.md#참고-소스까지-함께-받기)를 받았다면 노트북의 선택 실습이나 터미널에서 [GraphRAG 관계와 원문](../02_주차별_실습개발/04주차_GraphRAG_인덱싱/README.md)과 [AutoRAG 단계별 결과](../02_주차별_실습개발/03주차_AutoRAG_검색_실험/README.md)를 확인할 수 있습니다. CSV가 없어도 기본 실습은 진행할 수 있습니다.
- 06~09와 12는 제한된 어휘와 [원문 주석](./01_Ontology/src/ontology.py)을 활용합니다. 지원하지 않는 표현이나 예외 조건을 놓칠 수 있습니다. `answered`는 코드가 인식한 항목을 채웠다는 뜻입니다. 인용의 의미와 실제 정답 여부는 원문으로 다시 확인합니다.
- 10은 마크다운 표에서 시작해 PDF 좌표와 작은 숫자 이미지까지 확인합니다. 선택 응용은 [출장정산 JSON](../02_주차별_실습개발/09주차_Univer_아키텍처와_문서_모델/출장정산.json)의 메모리 사본만 바꿉니다. 실제 엔진의 수식 계산은 [실습서 10](../02_주차별_실습개발/10주차_시트와_셀_수식_계산/README.md)에서 진행합니다.

## 복습과 테스트

**Linux 서버**

```bash
python3 -m unittest discover -s tests -v
python3 -m rag_lab.integrated
python3 -m rag_lab.integrated --detail
```

**Windows CMD**

```bat
python -m unittest discover -s tests -v
python -m rag_lab.integrated
python -m rag_lab.integrated --detail
```

첫 명령은 [검색](../tests/test_retrieval.py), [응용](../tests/test_application.py), [실습 실행기와 모델 응답 재생](../tests/test_foundation_practice.py)을 검사합니다. 참고 저장소가 없으면 해당 CSV 테스트는 `skipped`로 표시됩니다. `my_` 함수는 각 노트북의 확인 셀에서 검사합니다. 두 번째 명령은 개발용 Q 다섯 개를 A~D로 실행합니다. 세 번째 명령은 검색어, 라운드, 원문 ID, 인용과 종료 이유까지 출력합니다.

Q02에서 A와 C의 첫 검색은 같습니다. C가 두 번째에 어떤 단어로 무엇을 찾아냈는지 살펴보세요. `first_recall`은 첫 검색만 채점하므로 추가 검색 후에도 바뀌지 않습니다. Q05는 보류 여부를 따로 봅니다.

## 최종 평가

[평가 기준](./11_RAG_Evaluation/README.md#먼저-고정할-평가-규칙)과 검색 설정을 확정한 뒤에만 아래 명령을 실행합니다. 기본 실행과 노트북은 개발용 문항만 풉니다.

- Linux 서버에서 `python3 -m rag_lab.integrated --final --detail`
- Windows CMD에서 `python -m rag_lab.integrated --final --detail`

[실습서 08](../02_주차별_실습개발/08주차_통합_평가와_기술_선정/README.md)의 T 10문항을 네 구성으로 섞어 실행합니다. 출력은 한 줄에 JSON 한 건입니다. 같은 문항에서 설정을 다시 조정했다면 새 질문으로 평가하세요. 이 작은 규칙 기반 실험만으로 모델이나 상용 시스템의 성능 순위를 판단할 수 없습니다.
