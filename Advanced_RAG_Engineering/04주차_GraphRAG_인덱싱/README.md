# 4주차 · GraphRAG 인덱싱

← [3주차](../03주차_AutoRAG_검색_실험/README.md)　·　[전체 학습계획](../학습계획.md)　·　[공통 원문과 질문](../학습계획.md#공통-실습-자료)　·　[5주차](../05주차_GraphRAG_검색_전략/README.md) →

> **그래프에 ‘찰스 디킨스가 《크리스마스 캐럴》을 썼다’는 관계가 있다. 어떤 원문을 인용해야 할까?**

인덱싱은 질문을 받기 전에 문서를 검색 가능한 자료로 바꾸는 과정이다. 이번 주에는 완성된 결과에서 원문으로 거슬러 올라간 뒤, 반대로 문서가 관계와 보고서로 바뀌는 과정을 따라간다.

**준비** · 저장소의 [테스트용 CSV](../[학습참고]/graphrag/tests/verbs/data)와 PowerShell을 사용한다. 이번 주에는 생성 모델과 임베딩 모델을 호출하지 않는다.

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

[테이블 스키마](../[학습참고]/graphrag/packages/graphrag/graphrag/data_model/schemas.py)의 `ID`와 `SHORT_ID`를 비교한다. 화면에 표시할 때는 짧은 `human_readable_id`가 편하다. 서로 다른 표의 레코드를 연결할 때는 참조 열이 실제로 가리키는 `id`를 사용한다.

### 실습 1 · 첫 번째 관계와 연결된 청크 찾기

`학습계획.md`가 있는 폴더의 PowerShell에서 실행한다. 이 예제 CSV에는 ID 목록이 작은따옴표로 감싸진 문자열로 들어 있다. Parquet에서 읽은 목록에는 아래 문자열 분리 방식을 적용할 필요가 없다.

```powershell
$sample = '.\[학습참고]\graphrag\tests\verbs\data'
$entities = Import-Csv -LiteralPath "$sample\entities.csv" -Encoding UTF8
$relations = Import-Csv -LiteralPath "$sample\relationships.csv" -Encoding UTF8
$units = Import-Csv -LiteralPath "$sample\text_units.csv" -Encoding UTF8
$edge = $relations[0]
$edge | Format-List source, target, description, weight
$entities | Where-Object { $_.title -in @($edge.source, $edge.target) } |
    Format-Table title, type -AutoSize

$sourceIds = $edge.text_unit_ids -split "'"
$linked = $units | Where-Object { $sourceIds -contains $_.id }
foreach ($unit in $linked) {
    Write-Output "청크 $($unit.human_readable_id)"
    $unit.text -split '\r?\n' |
        Select-String -SimpleMatch -Pattern $edge.source |
        Select-Object -First 2 -ExpandProperty Line
}
```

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

청크 ID가 연결된 사실과 그 청크가 특정 주장을 뒷받침하는지는 따로 기록한다. 원문 전체는 같은 창에서 `$linked[0].text`와 `$linked[1].text`로 확인한다.

## 08회차 · 표준 인덱싱을 실행 순서대로 읽기

[build_index()](../[학습참고]/graphrag/packages/graphrag/graphrag/api/index.py)가 [PipelineFactory](../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/factory.py)에서 단계를 선택한다. [run_pipeline()](../[학습참고]/graphrag/packages/graphrag/graphrag/index/run/run_pipeline.py)은 선택된 워크플로를 순서대로 호출한다. 먼저 `_standard_workflows` 목록을 읽고 필요한 파일만 연다.

| 단계 | 입력에서 출력으로 | 실제 처리 |
|---|---|---|
| [원문 분할](../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/create_base_text_units.py) | 문서 → 청크 | 각 청크에 `document_id`를 남기고 텍스트에서 ID를 계산한다. |
| [개체·관계 추출](../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/extract_graph.py) | 청크 → 개체와 관계 후보 | 생성 모델에 개체 유형과 텍스트를 전달한다. |
| [병합](../[학습참고]/graphrag/packages/graphrag/graphrag/index/operations/extract_graph/extract_graph.py) | 여러 후보 → 개체표와 관계표 | 개체는 제목·유형, 관계는 출발점·도착점으로 묶고 원문 ID를 모은다. 추가 설명 요약에는 모델을 사용할 수 있다. |
| [군집화](../[학습참고]/graphrag/packages/graphrag/graphrag/index/operations/cluster_graph.py) | 관계와 가중치 → 커뮤니티 | 연결 방향을 정규화한 무방향 그래프에 계층적 Leiden 알고리즘을 적용한다. |
| [보고서 작성](../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/create_community_reports.py) | 커뮤니티별 정보 → 요약과 주요 발견 | 생성 모델이 관련 정보를 종합한다. |
| [임베딩](../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/generate_text_embeddings.py) | 설정된 텍스트 필드 → 벡터 | 청크 본문, 개체 설명, 보고서 본문 등 설정한 대상을 임베딩 모델로 변환한다. |

**커뮤니티를 읽을 때** · 같은 묶음에 들어갔다는 사실은 서로 긴밀하게 연결됐다는 단서다. 예를 들어 재무팀과 부서장이 같은 커뮤니티에 있어도 누가 승인했는지는 원래 관계 설명과 근거에서 확인해야 한다.

### 실습 2 · 직접 한 단계를 바꿔 생각해 보기

- D01에서는 ‘분실확인서’, D02에서는 ‘분실 확인서’로 추출됐다. [병합 함수](../[학습참고]/graphrag/packages/graphrag/graphrag/index/operations/extract_graph/extract_graph.py)의 그룹 기준에서 어느 문제가 생길 수 있을까?
- 반대로 다른 업무의 동명 서류가 같은 유형과 이름을 사용한다면 어떤 정보가 섞일 수 있을까?
- [두 인덱싱 방식](../[학습참고]/graphrag/docs/index/methods.md)을 읽는다. Fast 방식은 명사구의 동시 출현을 관계로 사용한다. ‘승인’과 ‘지급’을 구별해야 하는 이번 실습에서 그 관계만으로 무엇까지 확정할 수 있을까?

## 이번 주 기록

| 관계 설명 | 연결된 청크 | 직접 근거 문구 | 유형 또는 연결 오류 | 검토 결과 |
|---|---|---|---|---|
| 디킨스가 작품을 썼다 | 0, 38 | 청크 0의 저자 표기 | 작품 유형이 EVENT | 저자 확인, 유형 재검토 |
| 두 번째로 선택한 관계 |  |  |  |  |

- [ ] `$edge = $relations[1]`로 바꿔 두 번째 관계를 확인했다.
- [ ] `relationships.text_unit_ids → text_units.id → text_units.document_id → documents.id`를 설명할 수 있다.
- [ ] 모델 호출 비용이 드는 단계와 코드로 계산하는 단계를 구분했다.

**다음 주에 가져갈 것** · 청크, 개체, 관계, 보고서가 각각 답할 수 있는 질문을 하나씩 적는다. 검색 방식마다 어느 표를 읽는지 예측해 본다.

[다음 주 · GraphRAG 검색 전략](../05주차_GraphRAG_검색_전략/README.md) →
