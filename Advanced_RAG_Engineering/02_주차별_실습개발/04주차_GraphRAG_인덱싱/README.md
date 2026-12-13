# 4주차 · GraphRAG 인덱싱

← [3주차](../03주차_AutoRAG_검색_실험/README.md)　·　[전체 학습계획](../../학습계획.md)　·　[공통 원문과 질문](../../학습계획.md#공통-실습-자료)　·　[5주차](../05주차_GraphRAG_검색_전략/README.md) →

## 누적 프로젝트 · 검색에서 빠진 승인 규정을 원문까지 따라가기

3주차의 기준 검색에서 Q02의 승인 근거 D02는 5위다. 상위 세 건만 읽는다면 놓친다. 반면 Q04에 필요한 D06은 저장한 후보 전체에도 없다. **두 경우에 K를 늘리는 효과가 왜 다른지** 확인한 뒤, 그래프에는 두 규정의 근거가 어떻게 남는지 조사한다.

[실행 코드의 `run(history)`](./src/pipeline.py)는 1주차의 원문, 관계 주석, 검토한 별칭으로 인덱스를 만든다. 각 원문을 한 조각으로 유지하고, 서로 연결된 개체를 한 묶음으로 만들어 조건까지 담은 보고서를 쓴다. 2주차의 필수 근거와 3주차의 기준 검색 순위는 인덱스 생성 후 `missed_groups`를 계산하는 데 쓴다.

**저장 예시에서 따라갈 경로** · `data.community_reports.P01` → `communities.C01` → `relationships.R02` → `text_units.U-D02` → `documents.D02`. 기본 자료에서는 원문 6건이 개체 10개, 관계 6건, 보고서 4건으로 연결된다. 이 결과를 다음 주 네 검색 방식이 함께 읽는다.

**실행** · `Advanced_RAG_Engineering` 폴더에서 실행한다. [프로젝트 실행 안내](../README.md) · [저장 예시](./결과예시/week04.json)

| 환경 | 명령 |
|---|---|
| Linux Bash | `python3 -m rag_lab.weekly --through 04` |
| Windows CMD | `python -m rag_lab.weekly --through 04` |

| 실습 노트북 | 직접 바꿔 볼 조건과 확인할 결과 |
|---|---|
| [01 · 후보와 상위 K](./notebooks/01_ranking_gaps.ipynb) | 후보 수를 줄이고 K를 늘리며 Q02와 Q04의 누락 위치를 구분한다. |
| [02 · 원문 구간](./notebooks/02_source_spans.ipynb) | 지급 조건 가운데에서 자른 뒤 겹침과 원문 글자 위치를 대조한다. |
| [03 · 별칭으로 연결하기](./notebooks/03_entity_aliases.ipynb) | 원래 표기, 검토한 별칭, 접미사 병합에서 가능한 승인 경로를 비교한다. |
| [04 · 연결 요소와 보고서](./notebooks/04_connected_reports.ipynb) | 출처가 없는 연결 하나가 어떤 묶음을 합치는지 시험용 사본으로 확인한다. |
| [05 · 출처 역추적](./notebooks/05_provenance_audit.ipynb) | 끊어진 조각 ID와 다른 원문으로 이어진 ID를 구분하고 개정 영향을 찾는다. |

여기서는 사람이 붙인 주석, 연결 요소 탐색, 문장 조립을 사용한다. 공식 GraphRAG의 모델 추출, 계층적 군집화, 생성 요약은 실행하지 않는다. [실제 예시 색인과 API 입력](../../01_주제별_개념학습/04_GraphRAG/실습/02_실제_색인과_API_입력.ipynb)과 [근거 경로와 영향 추적](../../01_주제별_개념학습/02_Knowledge_Graph/실습/05_근거_경로와_영향_추적.ipynb)에서 자료 구조를 더 살펴볼 수 있다.

## 참고 소스로 구조 확인하기

> **그래프에 ‘찰스 디킨스가 《크리스마스 캐럴》을 썼다’는 관계가 있다. 어떤 원문을 인용해야 할까?**

인덱싱은 질문을 받기 전에 문서를 검색 가능한 자료로 바꾸는 과정이다. 이번 주에는 완성된 결과에서 원문으로 거슬러 올라간 뒤, 반대로 문서가 관계와 보고서로 바뀌는 과정을 따라간다.

**준비** · [참고 소스](../../../README.md#참고-소스까지-함께-받기)의 [테스트용 CSV](../../[학습참고]/graphrag/tests/verbs/data)를 Python 표준 라이브러리로 읽는다. 이번 주에는 생성 모델과 임베딩 모델을 호출하지 않는다.

## 07회차 · 관계 하나에서 근거 문장 찾기

### 먼저 구분할 열

| 테이블 | 질문 | 핵심 열 |
|---|---|---|
| `documents` | 어느 문서인가? | `id`, `title`, `text` |
| `text_units` | 문서의 어느 부분인가? | `id`, `document_id`, `text` |
| `entities` | 무엇에 관한 내용인가? | `title`, `type`, `description`, `text_unit_ids` |
| `relationships` | 두 대상이 어떻게 연결됐나? | `source`, `target`, `description`, `weight`, `text_unit_ids` |
| `communities` | 어떤 대상들이 같은 묶음에 들어갔나? | `community`, `level`, `entity_ids`, `relationship_ids` |
| `community_reports` | 그 묶음을 어떻게 요약했나? | `community`, `summary`, `findings`, `full_content` |

[테이블 스키마](../../[학습참고]/graphrag/packages/graphrag/graphrag/data_model/schemas.py)의 `ID`와 `SHORT_ID`를 비교한다. 화면에 표시할 때는 짧은 `human_readable_id`가 편하다. 서로 다른 표의 레코드를 연결할 때는 참조 열이 실제로 가리키는 `id`를 사용한다.

### 실습 1 · 첫 번째 관계와 연결된 청크 찾기

`Advanced_RAG_Engineering`에서 아래 명령 중 하나를 실행한다. `--relation 1`은 머리글을 제외한 첫 번째 관계를 고른다. 출력에서 관계 설명과 가중치, 두 개체의 유형, 연결된 청크와 출발 개체의 이름이 나온 줄을 찾는다.

**Linux 서버**

```bash
python3 -m rag_lab.graph_search --relation 1
```

**Windows CMD**

```bat
python -m rag_lab.graph_search --relation 1
```

[graph_search.py](../../01_주제별_개념학습/04_GraphRAG/src/graph_search.py)에서 `_load_relation_and_units`가 `relationships.csv`의 `text_unit_ids`를 `text_units.csv`의 `id`와 연결하는 과정을 읽는다. 예제 CSV에서는 작은따옴표로 감싼 ID들을 문자열에서 꺼낸다. Parquet에서 이미 목록으로 읽었다면 이 변환을 생략한다.

한 번에 모든 표를 이해하려고 하기보다 다음 세 가지를 먼저 적는다.

1. 어떤 두 대상이 연결됐으며 `description`은 무엇을 주장하는가?
2. 연결된 청크 중 저자 이름과 그 역할을 직접 확인할 수 있는 청크는 무엇인가?
3. 작품의 유형과 작품에 대한 설명이 서로 어울리는가?

<details>
<summary>현재 예제의 확인 결과</summary>

- 첫 관계는 `CHARLES DICKENS → A CHRISTMAS CAROL`이다. 두 대상의 이름만으로는 저자 관계인지 알 수 없다. `description`에 저자라는 설명이 있다.
- 연결된 청크는 0과 38이다. 0에는 `Author: Charles Dickens`라는 직접 근거가 있다. 38에서는 저자의 전체 이름이 검색되지 않는다. 이름 검색은 단서이므로 최종 판단은 원문을 읽고 한다.
- `A CHRISTMAS CAROL`의 유형은 `EVENT`다. 설명에는 소설이라고 적혀 있다. 개체 이름과 관계가 맞아도 유형이 잘못될 수 있다.

</details>

청크 ID가 연결된 사실과 그 청크가 특정 주장을 뒷받침하는지는 따로 기록한다. 위 명령 끝에 `--full-text`를 붙여 연결된 청크의 원문 전체를 읽는다.

## 08회차 · 표준 인덱싱을 실행 순서대로 읽기

[build_index()](../../[학습참고]/graphrag/packages/graphrag/graphrag/api/index.py)가 [PipelineFactory](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/factory.py)에서 단계를 선택한다. [run_pipeline()](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/run/run_pipeline.py)은 선택된 워크플로를 순서대로 호출한다. 먼저 `_standard_workflows` 목록을 읽고 필요한 파일만 연다.

| 단계 | 입력에서 출력으로 | 실제 처리 |
|---|---|---|
| [원문 분할](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/create_base_text_units.py) | 문서 → 청크 | 각 청크에 `document_id`를 남기고 텍스트에서 ID를 계산한다. |
| [개체·관계 추출](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/extract_graph.py) | 청크 → 개체와 관계 후보 | 생성 모델에 개체 유형과 텍스트를 전달한다. |
| [병합](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/operations/extract_graph/extract_graph.py) | 여러 후보 → 개체표와 관계표 | 개체는 제목·유형, 관계는 출발점·도착점으로 묶고 원문 ID를 모은다. 추가 설명 요약에는 모델을 사용할 수 있다. |
| [군집화](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/operations/cluster_graph.py) | 관계와 가중치 → 커뮤니티 | 연결 방향을 정규화한 무방향 그래프에 계층적 Leiden 알고리즘을 적용한다. |
| [보고서 작성](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/create_community_reports.py) | 커뮤니티별 정보 → 요약과 주요 발견 | 생성 모델이 관련 정보를 종합한다. |
| [임베딩](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/generate_text_embeddings.py) | 설정된 텍스트 필드 → 벡터 | 청크 본문, 개체 설명, 보고서 본문 등 설정한 대상을 임베딩 모델로 변환한다. |

**커뮤니티를 읽을 때** · 같은 묶음에 들어갔다는 사실은 서로 긴밀하게 연결됐다는 단서다. 예를 들어 재무팀과 부서장이 같은 커뮤니티에 있어도 누가 승인했는지는 원래 관계 설명과 근거에서 확인해야 한다.

### 실습 2 · 직접 한 단계를 바꿔 생각해 보기

- D01에서는 ‘분실확인서’, D02에서는 ‘분실 확인서’로 추출됐다. [병합 함수](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/operations/extract_graph/extract_graph.py)의 그룹 기준에서 어느 문제가 생길 수 있을까?
- 반대로 다른 업무의 동명 서류가 같은 유형과 이름을 사용한다면 어떤 정보가 섞일 수 있을까?
- [두 인덱싱 방식](../../[학습참고]/graphrag/docs/index/methods.md)을 읽는다. Fast 방식은 명사구의 동시 출현을 관계로 사용한다. ‘승인’과 ‘지급’을 구별해야 하는 이번 실습에서 그 관계만으로 무엇까지 확정할 수 있을까?

## 이번 주 기록

| 관계 설명 | 연결된 청크 | 직접 근거 문구 | 유형 또는 연결 오류 | 검토 결과 |
|---|---|---|---|---|
| 디킨스가 작품을 썼다 | 0, 38 | 청크 0의 저자 표기 | 작품 유형이 EVENT | 저자 확인, 유형 재검토 |
| 두 번째로 선택한 관계 |  |  |  |  |

- [ ] `--relation 2`로 바꿔 두 번째 관계를 확인했다.
- [ ] `relationships.text_unit_ids → text_units.id → text_units.document_id → documents.id`를 설명할 수 있다.
- [ ] 모델 호출 비용이 드는 단계와 코드로 계산하는 단계를 구분했다.

**다음 주에 가져갈 것** · 청크, 개체, 관계, 보고서가 각각 답할 수 있는 질문을 하나씩 적는다. 검색 방식마다 어느 표를 읽는지 예측해 본다.

[다음 주 · GraphRAG 검색 전략](../05주차_GraphRAG_검색_전략/README.md) →
