# 5주차 · GraphRAG 검색 전략

← [4주차](../04주차_GraphRAG_인덱싱/README.md)　·　[전체 학습계획](../../학습계획.md)　·　[공통 원문과 질문](../../학습계획.md#공통-실습-자료)　·　[6주차](../06주차_업무_온톨로지_적용/README.md) →

## 누적 프로젝트 · 질문과 인덱스를 고정하고 네 경로 비교하기

[실행 코드의 `run(history)`](./src/pipeline.py)는 2주차 질문과 4주차 인덱스를 받아 방식별로 검색한다. `search_graph(question, index, method)`는 원문 ID 순위를 반환한다. 개체나 보고서 선택 과정까지 보고 싶다면 같은 인수로 `search_context`를 호출한다. 필수 근거와 K는 검색 후 채점에만 쓴다.

| 교육용 방식 | 검색 과정 | 기본 자료에서 확인할 차이 |
|---|---|---|
| `basic` | 원문 조각을 문자 두 글자 벡터로 채점한다. | Q02에서 승인 근거 D02가 5위로 밀린다. |
| `local` | 유사한 출발 개체 두 개에서 각각 두 단계까지 관계를 따라간다. | Q03은 D04, D05, D06을 순서대로 회수한다. |
| `global` | 질문에 관계명을 더해 BM25로 보고서를 고르고 이어진 원문을 모은다. | Q04에서 Local이 놓친 공통 지급 규정 D06까지 찾는다. |
| `drift` | 관련 보고서에 있는 업무 대상을 골라 최대 세 번 Local을 호출한다. | Q03에서 해외 분실 절차와 지급 업무를 따로 탐색한다. |

네 방식 모두 Python으로 검색 과정을 재현한다. 공식 GraphRAG 인덱싱이나 모델의 답변 생성은 실행하지 않는다. 측정값은 이 개발 자료의 근거 회수율이다. `data.results.Q03.local`에서 출발점, 관계 ID, 원문 순위와 `top_k`를 비교하고 `data.recovered_groups`에서 3주차에 빠진 근거를 어떤 방식이 찾았는지 확인한다. 6주차에서는 Local의 상위 K에 남은 관계를 검증한다.

**실행** · `Advanced_RAG_Engineering` 폴더에서 실행한다. [프로젝트 실행 안내](../README.md) · [저장 예시](./결과예시/week05.json)

| 환경 | 명령 |
|---|---|
| Linux Bash | `python3 -m rag_lab.weekly --through 05` |
| Windows CMD | `python -m rag_lab.weekly --through 05` |

| 실습 노트북 | 직접 확인할 질문 |
|---|---|
| [01 · Basic 순위](./notebooks/01_basic_ranking.ipynb) | 질문과 겹치는 두 글자가 달라지면 원문 순위가 어떻게 바뀔까? |
| [02 · Local 탐색](./notebooks/02_local_hops.ipynb) | 더 깊이 따라가는 것과 출발 개체를 추가하는 것은 언제 다르게 작동할까? |
| [03 · Global 보고서](./notebooks/03_global_reports.ipynb) | 지급 조건이 요약에서 지워져도 원문 재현율은 그대로일 수 있을까? |
| [04 · DRIFT 예산](./notebooks/04_drift_budget.ipynb) | 후속 질문이 없을 때와 예산을 모두 썼을 때를 어떻게 구별할까? |
| [05 · 네 방식 비교](./notebooks/05_retrieval_comparison.ipynb) | K를 줄이거나 누락 기록을 지우면 어떤 결과가 달라질까? |

[Basic·Local·Global 비교](../../01_주제별_개념학습/04_GraphRAG/실습/03_Basic_Local_Global_비교.ipynb) · [DRIFT 후속 질의와 예산](../../01_주제별_개념학습/04_GraphRAG/실습/05_DRIFT_후속_질의와_예산.ipynb)

## 참고 소스로 검색 방식 확인하기

> **Q02의 승인자가 빠졌다. 원문 검색이 놓쳤는지, 그래프에 승인 관계가 없는지, 모델이 답변에서 생략했는지 어떻게 구분할까?**

이번 주에는 **같은 인덱스로 검색 방식만 바꾼다.** 답변을 비교하기 전에 각 방식이 모델에 어떤 자료를 전달했는지 확인한다.

## 09회차 · 검색 준비와 인덱스 점검

### 모델이 없어도 할 수 있는 실습

[질의 진입점](../../[학습참고]/graphrag/packages/graphrag/graphrag/cli/main.py)에서 `match method`를 찾는다. [방식별 데이터 로딩](../../[학습참고]/graphrag/packages/graphrag/graphrag/cli/query.py)의 각 `run_*_search`에서 `output_list`를 확인한다. 아래 표를 보기 전에 각 방식이 원문 청크를 직접 읽는지 먼저 예상해 본다.

| 방식 | 출발점 | 어떤 근거가 보일 것으로 예상하는가? |
|---|---|---|
| [Basic](../../[학습참고]/graphrag/packages/graphrag/graphrag/query/structured_search/basic_search/basic_context.py) | 질문과 비슷한 원문 청크 | Q01에 직접 답하는 D03 |
| [Local](../../[학습참고]/graphrag/packages/graphrag/graphrag/query/structured_search/local_search/mixed_context.py) | 질문과 관련된 개체에서 관계·청크·보고서로 확장 | Q02의 분실확인서, 소속 부서장, D01과 D02 |
| [Global](../../[학습참고]/graphrag/packages/graphrag/graphrag/query/structured_search/global_search/search.py) | 커뮤니티 보고서 묶음별로 부분 답변을 만들고 종합 | Q04의 국내외 절차와 차이를 담은 보고서 |
| [DRIFT](../../[학습참고]/graphrag/packages/graphrag/graphrag/query/structured_search/drift_search/search.py) | 관련 보고서에서 추가 질문을 만들고 Local을 반복 | Q03의 승인자와 지급 담당을 각각 확인하는 근거 |

**코드와 대조하기** · Basic은 `text_units`를 읽는다. Global은 `entities`, `communities`, `community_reports`를 읽는다. Local과 DRIFT는 이 세 표에 `text_units`와 `relationships`를 더한다. Local은 `covariates`도 있으면 읽는다. 그래서 Global 답변에서 원문을 확인하려면 보고서에서 커뮤니티를 거쳐 관련 청크를 찾는 과정이 따로 필요하다.

[예제 인덱스](../../[학습참고]/graphrag/docs/examples_notebooks/inputs/operation%20dulce)의 파일을 [Local](../../[학습참고]/graphrag/docs/examples_notebooks/local_search.ipynb), [Global](../../[학습참고]/graphrag/docs/examples_notebooks/global_search.ipynb), [DRIFT](../../[학습참고]/graphrag/docs/examples_notebooks/drift_search.ipynb) 노트북에서 어떻게 불러오는지 읽는다. 이 자료는 영어 소설 예제다. 가상 출장비 규정의 실측 결과와 분리한다.

### 모델이 준비된 경우에만 실행하기

[시작 안내](../../[학습참고]/graphrag/docs/get_started.md)와 [버전 요구사항](../../[학습참고]/graphrag/packages/graphrag/pyproject.toml)을 확인한다. 아래는 GraphRAG CLI가 설치된 별도 가상환경에서 실행하는 예다. 인덱싱과 질의에는 모델 호출 비용이 발생할 수 있다.

1. `Advanced_RAG_Engineering`에서 `graphrag init --root lab/graph-v1`을 한 번 실행한다. 기존 실험이 있으면 새 이름을 사용한다. `--force`는 기존 설정과 프롬프트를 덮어쓸 수 있다.
2. `lab/graph-v1/input/`에 `D01.txt`부터 `D06.txt`까지 UTF-8로 저장한다. 각 파일에는 공통 표의 해당 원문만 넣고 파일명과 ID의 대응을 유지한다.
3. [설정 템플릿](../../[학습참고]/graphrag/packages/graphrag/graphrag/config/init_content.py)을 보며 `settings.yaml`의 `completion_models`와 `embedding_models`에 정한 모델, 공급자, 연결 경로를 확인한다. 키 원문은 실험 기록에 남기지 않는다.
4. [Basic 설정](../../[학습참고]/graphrag/packages/graphrag/graphrag/config/models/basic_search_config.py)의 `basic_search.k`는 이 소스에서 기본 10이다. 여섯 청크가 모두 들어가는 상황을 피하려면 Q01~Q03을 실험할 때 기존 `basic_search` 아래에 `k: 3`을 둔다. Q04의 청크 비교에서는 5를 사용하고 기록한다.
5. `graphrag index --root lab/graph-v1 --dry-run`으로 설정을 검사한다. 이 단계에서는 인덱스가 만들어지지 않는다. 검사를 통과하면 아래 두 명령 중 환경에 맞는 하나를 실행한다. `&&` 뒤의 파일 목록은 인덱싱이 성공한 경우에만 표시된다.

**Linux 서버**

```bash
graphrag index --root lab/graph-v1 && ls -l lab/graph-v1/output
```

**Windows CMD**

```bat
graphrag index --root lab/graph-v1 && dir "lab\graph-v1\output"
```

**질의 전에 확인할 것** · 원문, 청크, 개체, 관계, 커뮤니티, 보고서 테이블이 생성됐는지 본다. 파일이 있어도 필요한 행이 비어 있을 수 있다. Q02의 서류와 승인자 관계를 한 건 직접 확인한다. 개체·관계가 전혀 추출되지 않으면 [6주차](../06주차_업무_온톨로지_적용/README.md)의 원인 진단부터 진행한다.

## 10회차 · 같은 질문을 두 방식으로 비교하기

### 비교할 순서

1. **Q02 · Basic과 Local** — 서류명만 있는 D01에서 끝나는지, 승인자를 담은 D02까지 전달하는지 확인한다.
2. **Q04 · Local과 Global** — 국내·해외 서류, 각각의 승인자, 승인 후 지급이라는 공통 절차를 표시한다. 국내 기준을 해외에 잘못 적용한 문장이 있는지 본다.
3. **Q03 · Local과 DRIFT** — 추가 질문이 새 근거를 찾았는지, 같은 설명을 반복하는 데 호출을 사용했는지 구분한다.
4. **Q05 · 답변 보류** — 관련 청크가 있어도 택시비 한도가 그 안에 있는지 확인한다. 숫자 7을 한도와 연결하면 D03을 잘못 사용한 것이다.

**Linux 서버와 Windows CMD 공통** · 아래 명령은 한 줄씩 실행한다. Basic 검색이 실패하면 오류를 먼저 확인하고, 성공하면 같은 질문으로 Local 검색을 실행한다.

```sh
graphrag query "국내 출장 영수증을 잃어버렸다. 필요 서류와 승인자는?" --root lab/graph-v1 --method basic
graphrag query "국내 출장 영수증을 잃어버렸다. 필요 서류와 승인자는?" --root lab/graph-v1 --method local
```

### 결과의 근거까지 확인하기

CLI는 답변을 출력한다. [검색 API](../../[학습참고]/graphrag/packages/graphrag/graphrag/api/query.py)의 비스트리밍 함수는 답변과 `context_data`를 함께 반환한다. 아래는 현재 소스의 CLI 보조 함수를 Python 스크립트에서 직접 호출하는 예다. 실행하면 Local 질의가 한 번 더 발생한다.

```python
from pathlib import Path
from graphrag.cli.query import run_local_search

answer, context = run_local_search(
    data_dir=None,
    root_dir=Path("lab/graph-v1").resolve(),
    community_level=2,
    response_type="Multiple Paragraphs",
    streaming=False,
    query="국내 출장 영수증을 잃어버렸다. 필요 서류와 승인자는?",
    verbose=False,
)
for table, rows in context.items():
    print(table, len(rows))
    print(rows.head(3) if hasattr(rows, "head") else rows)
```

위 코드는 빠르게 살펴볼 수 있게 표마다 처음 3행만 보여 준다. 누락 여부는 전체 행에서 확인한다. `in_context` 열이 있다면 값이 참인 항목을 골라 모델에 전달된 근거를 판단한다.

원문 청크 ID가 `D01`과 다르면 4주차의 참조 관계로 문서 제목이나 파일명까지 확인한다. 보고서 번호와 원문 청크 번호를 같은 ID로 간주하지 않는다. [Basic 구현](../../[학습참고]/graphrag/packages/graphrag/graphrag/query/structured_search/basic_search/basic_context.py)은 검색한 ID를 집합으로 바꾼 뒤 원문 목록을 걸러 내므로, 표시 순서를 검색 순위로 사용하려면 원래 검색 결과의 순서도 확인해야 한다.

## 이번 주 기록

| 질문 | 비교한 방식 | 전달된 원문·보고서 | 맞힌 사실 / 필수 사실 | 빠진 사실 | 호출 수·소요 시간 |
|---|---|---|---|---|---|
| Q02 | Basic / Local |  |  |  |  |
| Q04 | Local / Global |  |  |  |  |
| Q03 | Local / DRIFT |  |  |  |  |

- [ ] 개체 추출 실패, 검색 누락, 답변 누락을 구분했다.
- [ ] Global 답변은 보고서에 담긴 사실과 원문을 대조했다.
- [ ] 가상 문서 6건에서 관찰한 결과와 더 큰 자료에서 검증할 가설을 나눠 적었다.

**다음 주에 가져갈 것** · 실제 실행했다면 원본 설정, 추출된 개체·관계와 Q02·Q03 결과를 보존한다. 모델 없이 진행했다면 4주차의 잘못 분류된 작품 사례와 1주차의 관계표를 사용한다.

[다음 주 · 업무 온톨로지 적용](../06주차_업무_온톨로지_적용/README.md) →
