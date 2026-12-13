# 3주차 · AutoRAG Legacy 검색 실험

← [2주차](../02주차_RAG_평가_데이터와_지표/README.md)　·　[전체 학습계획](../학습계획.md)　·　[공통 원문과 질문](../학습계획.md#공통-실습-자료)　·　[4주차](../04주차_GraphRAG_인덱싱/README.md) →

> **서류와 승인자를 각각 찾아낸 두 검색기의 결과를 어떻게 합칠까?**

이번 주에 읽을 코드는 [AutoRAG의 Python 버전](../[학습참고]/AutoRAG/legacy/README.md)이다. `[학습참고]/AutoRAG/src`의 에이전트는 7주차에 다룬다. 2주차에서 만든 정답표를 고정하고, 검색 방법을 바꿨을 때 어느 단계에서 순위가 변하는지 살펴본다.

**준비** · 예제 결과를 읽을 때는 PowerShell, 순위 계산에는 Python만 있으면 된다. 실제 파이프라인 실행은 [설치 안내](../[학습참고]/AutoRAG/legacy/docs/source/install.md)를 따라 별도 Python 3.11 환경에서 진행한다.

## 05회차 · 설정 파일 한 줄이 결과표 한 행이 되기까지

### 먼저 알아둘 네 가지

[모의 실험 설정](../[학습참고]/AutoRAG/legacy/tests/resources/simple_mock.yaml)에서 `node_lines`를 찾고 다음 표와 대조한다.

| 용어 | 의미 | 파일에 있는 예 |
|---|---|---|
| Node Line | 함께 실행할 단계의 순서 | `retrieve_node_line` |
| Node | 해결할 작업 | `lexical_retrieval`, `semantic_retrieval`, `hybrid_retrieval` |
| Module | 그 작업에 사용할 구체적인 구현 | `bm25`, `vectordb`, `hybrid_rrf` |
| Strategy | 어떤 점수로 후보를 선택할지 정하는 규칙 | `retrieval_f1`과 `retrieval_recall` |

예를 들어 벡터 검색 단계에는 두 컬렉션이 후보로 들어간다. 두 설정의 임베딩이 모두 `mock`이므로 파이프라인이 연결되는지 확인할 때 유용하다. 한국어 임베딩 모델의 우열을 판단하려면 실제 임베딩으로 다시 실험해야 한다.

### 소스에서 따라갈 순서

1. [Evaluator.start_trial()](../[학습참고]/AutoRAG/legacy/autorag/evaluator.py)에서 QA와 원문 검증, 실험 디렉토리 생성, BM25와 벡터 인덱스 준비, 단계 실행 부분을 찾는다.
2. [run_node_line()](../[학습참고]/AutoRAG/legacy/autorag/node_line.py)에서 이전 결과가 `node.run`의 입력이 되는 줄을 찾는다.
3. [Node.get_param_combinations()](../[학습참고]/AutoRAG/legacy/autorag/schema/node.py)에서 설정의 후보를 조합하고 [키워드 검색 단계](../[학습참고]/AutoRAG/legacy/autorag/nodes/lexicalretrieval/run.py)에서 각 후보를 평가한다.
4. [find_best()](../[학습참고]/AutoRAG/legacy/autorag/nodes/retrieval/run_util.py)에서 속도 조건을 확인한 뒤 [select_best_average()](../[학습참고]/AutoRAG/legacy/autorag/strategy.py)로 이동한다. 기본 방식은 지정된 지표의 평균이 가장 높은 후보를 고른다.

각 단계에서 선택한 결과가 다음 단계로 넘어간다. 앞 단계에서 탈락한 검색기가 다른 재순위화 모델과 조합됐을 때 어떤 결과를 낼지는 별도 실험이 필요하다.

### 실습 1 · 이미 완료된 실험 읽기

다음은 저장소에 포함된 **별도 실험**이다. 루트 폴더의 PowerShell에서 실행한다.

```powershell
$trial = '.\[학습참고]\AutoRAG\legacy\tests\resources\result_project\0'
Import-Csv -LiteralPath "$trial\summary.csv" |
    Format-Table node_type, best_module_name, best_module_filename -AutoSize
Import-Csv -LiteralPath "$trial\pre_retrieve_node_line\query_expansion\summary.csv" |
    Format-Table filename, module_name, query_expansion_retrieval_recall, is_best -AutoSize
```

첫 표에서 단계별로 선택한 모듈을 확인한다. 두 번째 표에서는 세 후보 모두 Recall이 1.0이다. [상세 CSV](../[학습참고]/AutoRAG/legacy/tests/resources/result_project/0/pre_retrieve_node_line/query_expansion/summary.csv)에서 Precision과 F1도 비교해 보자. 점수가 모두 같다면 `each_average.index(max(each_average))`가 어느 후보를 고를까? 이 예에서 `is_best=True`만 보고 첫 후보가 더 정확하다고 말할 수 있을까?

## 06회차 · 키워드 검색, 벡터 검색, 순위 결합 비교

### 각 단계에서 바뀌는 것

| 방법 | 점수를 매기는 단서 | Q02에서 해 볼 관찰 |
|---|---|---|
| [BM25](../[학습참고]/AutoRAG/legacy/autorag/nodes/lexicalretrieval/bm25.py) | 질문과 문서에 겹친 토큰, 희소성, 길이 | ‘잃어버렸다’와 ‘분실’의 차이, ‘분실확인서는’의 조사 처리 |
| [벡터 검색](../[학습참고]/AutoRAG/legacy/autorag/nodes/semanticretrieval/vectordb.py) | 임베딩 공간에서 질문과 청크의 유사도 | 표현이 달라도 D01이 올라오는지, 해외 규정 D04와 섞이는지 |
| [RRF](../[학습참고]/AutoRAG/legacy/autorag/nodes/hybridretrieval/hybrid_rrf.py) | 여러 검색 목록에서 받은 순위 | 서로 다른 점수 단위를 섞지 않고 두 목록의 순서를 결합 |
| [재순위화](../[학습참고]/AutoRAG/legacy/autorag/nodes/passagereranker/run.py) | 질문과 검색된 각 후보를 다시 비교한 결과 | D02가 후보에 있을 때 최종 상위 K개로 올라오는지 |

### 실습 2 · RRF를 손으로 계산한 뒤 코드로 확인하기

Q02의 모의 순위를 사용한다. 첫 번째 문서에 `1/61`, 두 번째에 `1/62`를 부여한다. 한 목록에 등장하지 않은 문서는 그 목록에서 0점을 받는다. 60은 이번 예제에서 고정한 값이다.

```python
from collections import defaultdict

rankings = [["D01", "D04"], ["D02", "D01"]]
scores = defaultdict(float)
for ranking in rankings:
    for rank, doc_id in enumerate(ranking, start=1):
        scores[doc_id] += 1 / (60 + rank)

for doc_id in sorted(scores, key=scores.get, reverse=True):
    print(doc_id, round(scores[doc_id], 5))
```

**예상 순위** · D01은 두 목록에서 등장해 0.03252, D02는 0.01639, D04는 0.01613이다. 벡터 목록에서 D02를 제거하고 다시 계산한다. 후보 자체에 승인자 근거가 없으면 두 목록을 합쳐도 D02가 생기지 않는다. 7주차에는 이때 추가 검색이 필요한지 실험한다.

### 실습 3 · 실제 검색기가 준비됐다면

1. 2주차의 원문과 QA를 실험용 위치에 둔다. [예제 설정](../[학습참고]/AutoRAG/legacy/tests/resources/simple_mock.yaml)을 복사해 `top_k`를 확인한다. 원문이 6개뿐이므로 기본값 10으로 모든 문서를 가져오면 누락 차이를 읽기 어렵다.
2. 같은 질문을 BM25로 실행해 `space`와 `ko_kiwi` 두 토큰 분리 방식을 비교한다. `ko_kiwi`에는 `kiwipiepy`가 필요하다. 단어 분리 방법 외에는 조건을 유지한다.
3. 실제 임베딩으로 벡터 검색을 수행한다. 두 검색의 상위 5개 후보를 보존해 RRF 순위를 계산하고 Q01~Q03은 앞 3개, Q04는 앞 5개로 채점한다.
4. 가능하면 같은 후보를 재순위화한 결과와 비교한다. 실행 도중 한 방법이 실패했다면 해당 칸에 실패 원인을 남긴다. 빈 결과를 정상 점수로 처리하지 않는다.

## 이번 주 기록

| 질문 | 방법 | 후보 ID 순서 | 평가 K | 빠진 근거 | 원인 또는 다음 실험 |
|---|---|---|---:|---|---|
| Q02 | BM25 |  | 3 |  |  |
| Q02 | 벡터 |  | 3 |  |  |
| Q02 | RRF |  | 3 |  |  |
| Q02 | RRF 후 재순위화 |  | 3 |  |  |

- [ ] 후보에 없었던 문서와 순위가 낮아 제외된 문서를 구분했다.
- [ ] 예제 CSV, 모의 계산, 실제 실험 결과를 별도로 기록했다.
- [ ] 그래프 검색과 비교할 일반 검색 구성 하나를 골라 선정 이유를 적었다.

[다음 주 · GraphRAG 인덱싱](../04주차_GraphRAG_인덱싱/README.md) →
