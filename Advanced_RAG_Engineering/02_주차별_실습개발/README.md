# 02 · 주차별 실습개발

**12주 프로젝트 · 출장 규정을 검색해 정산표에 근거 남기기**　[과정 홈](../README.md)

[첫 노트북](./01주차_온톨로지와_지식그래프/notebooks/01_source_rows.ipynb)　·　[실습 체크리스트](./실습목록.md)　·　[기술별 실습 96편](../01_주제별_개념학습/README.md)　·　[실험 기록지](../lab/실험기록.md)

**국내 영수증을 잃어버린 직원의 정산표에 누가 승인자로 들어가야 할까?** 첫 주에는 제출 서류와 승인자를 서로 다른 원문에서 찾는다. 마지막 주에는 정산표의 `F2`에 입력된 값이 어느 규정에서 왔는지 역으로 확인한다.

## 첫날 30분

1. **5분**　[공통 문서 D01~D06](../학습계획.md#공통-실습-자료)을 읽고 ‘승인’과 ‘지급’의 주체를 각각 적는다.
2. **15분**　[첫 노트북](./01주차_온톨로지와_지식그래프/notebooks/01_source_rows.ipynb)을 위에서부터 실행한다. `# def my_...`를 완성하고 바로 아래 셀의 `통과`를 확인한다. 막힐 때는 마지막의 참고 풀이를 펼친다.
3. **10분**　아래 명령으로 1주차와 2주차를 실행한다. 1주차의 `data.paths`에서 국내 경로를 찾아 2주차의 `data.cases`에 있는 Q02 필수 근거와 대조한다. D01만 찾아도 충분한지 설명해 본다.

## 프로젝트 실행

저장소 최상위에서 시작한다. Python 3.11 이상을 사용한다. 기본 실행은 표준 라이브러리로 진행한다. 모델 서버, API 키, 참고 서브모듈 또는 Node.js가 없어도 된다. [참고 소스](../../README.md#참고-소스까지-함께-받기)가 있는 경우 일부 노트북에서 추가로 원본 코드와 예제 파일을 읽는다.

**Linux 서버**

```bash
cd Advanced_RAG_Engineering
python3 -m rag_lab.weekly --week 01
python3 -m rag_lab.weekly --week 02
python3 -m rag_lab.weekly --through 12
python3 -m rag_lab.weekly --verify
```

**Windows CMD**

```bat
cd Advanced_RAG_Engineering
python -m rag_lab.weekly --week 01
python -m rag_lab.weekly --week 02
python -m rag_lab.weekly --through 12
python -m rag_lab.weekly --verify
```

| 무엇을 하고 싶은가 | [실행기](../rag_lab/weekly.py)에 줄 옵션 |
|---|---|
| 한 주만 실행 | `--week 03`은 이미 저장한 1·2주차 파일을 읽고 3주차만 만든다. 이전 파일이 없으면 멈춘다. |
| 필요한 앞부분까지 한 번에 실행 | `--through 06`은 1~6주차를 순서대로 계산한다. 처음부터 `--through 12`를 사용해도 된다. |
| 실험을 별도 보관 | `--through 12 --run-dir lab/runs/alias-test`처럼 매번 같은 실험 경로를 지정한다. |
| 제공한 예시와 비교 | `--verify`는 새 임시 폴더에서 12주를 다시 계산해 각 주차 예시와 대조한다. 내 실험 파일은 변경하지 않는다. |
| 터미널에서 노트북 살펴보기 | `--notebook 07-03 --show`로 설명과 코드를 읽고 `--notebook 07-03`으로 저장 예시를 이용해 실행한다. |

[실습 노트북](./01주차_온톨로지와_지식그래프/notebooks/)은 Jupyter에서도 열 수 있다. 저장한 출력은 GitHub에서 바로 읽을 수 있다. 각 노트북의 첫 셀이 시작 폴더를 확인하고 이전 주차의 데이터를 메모리로 가져온다. **노트북을 실행해도 주차별 JSON은 바뀌지 않는다.** 사본에는 `연습_` 접두어를 붙여 원본 번호가 겹치지 않게 한다.

## 매주 무엇을 만들까

각 행의 주차를 열면 노트북 5편과 해당 기술의 설명이 있다. 주제별 과정과 프로젝트는 순서가 다르다. 예를 들어 검색 평가의 기초는 프로젝트 2주차부터 쓰고, 기술별 과정에서는 11단원에서 깊게 다룬다.

| 주차와 노트북 | 이전 결과를 활용하는 방법 | 실행 코드와 전달 결과 |
|---|---|---|
| [01 온톨로지와 지식그래프](./01주차_온톨로지와_지식그래프/README.md) | 가상 규정 6건에서 사람이 표시한 관계와 별칭을 확인한다. | [코드](./01주차_온톨로지와_지식그래프/src/pipeline.py) · [관계와 원문 위치](./01주차_온톨로지와_지식그래프/결과예시/week01.json) |
| [02 평가 데이터](./02주차_RAG_평가_데이터와_지표/README.md) | 1주차 관계표에 문항별 필수 근거가 있는지 확인한다. | [코드](./02주차_RAG_평가_데이터와_지표/src/pipeline.py) · [질문과 채점표](./02주차_RAG_평가_데이터와_지표/결과예시/week02.json) |
| [03 검색 실험](./03주차_AutoRAG_검색_실험/README.md) | 2주차 질문으로 일반 검색 4가지를 비교한다. | [코드](./03주차_AutoRAG_검색_실험/src/pipeline.py) · [순위와 기준 검색기](./03주차_AutoRAG_검색_실험/결과예시/week03.json) |
| [04 그래프 색인](./04주차_GraphRAG_인덱싱/README.md) | 3주차 상위 K개에서 빠진 원문을 관계와 텍스트 조각으로 추적한다. | [코드](./04주차_GraphRAG_인덱싱/src/pipeline.py) · [색인과 누락 목록](./04주차_GraphRAG_인덱싱/결과예시/week04.json) |
| [05 그래프 검색](./05주차_GraphRAG_검색_전략/README.md) | 4주차 색인에서 Basic·Local·Global·DRIFT의 동작을 비교한다. | [코드](./05주차_GraphRAG_검색_전략/src/pipeline.py) · [전략별 결과](./05주차_GraphRAG_검색_전략/결과예시/week05.json) |
| [06 업무 온톨로지](./06주차_업무_온톨로지_적용/README.md) | 5주차에서 가져온 관계를 최초 원문과 비교하고 역할·조건 오류를 찾는다. | [코드](./06주차_업무_온톨로지_적용/src/pipeline.py) · [검증된 관계](./06주차_업무_온톨로지_적용/결과예시/week06.json) |
| [07 Agentic RAG](./07주차_Agentic_RAG와_인용_검증/README.md) | 6주차에서 검증한 관계만 사용해 질문별 도구와 추가 검색을 결정한다. | [코드](./07주차_Agentic_RAG와_인용_검증/src/pipeline.py) · [검색·인용 이력](./07주차_Agentic_RAG와_인용_검증/결과예시/week07.json) |
| [08 통합 평가](./08주차_통합_평가와_기술_선정/README.md) | 7주차의 A~D 실행을 2주차 정답표로 채점한다. | [코드](./08주차_통합_평가와_기술_선정/src/pipeline.py) · [선택한 구성과 답변](./08주차_통합_평가와_기술_선정/결과예시/week08.json) |
| [09 정산표 연결](./09주차_Univer_아키텍처와_문서_모델/README.md) | 8주차에서 통과한 원문 인용을 국내·해외 정산 건과 연결한다. | [코드](./09주차_Univer_아키텍처와_문서_모델/src/pipeline.py) · [정산표와 요청](./09주차_Univer_아키텍처와_문서_모델/결과예시/week09.json) |
| [10 셀과 수식](./10주차_시트와_셀_수식_계산/README.md) | 9주차 정산표에서 금액을 바꿔 검산하고 되돌린다. | [코드](./10주차_시트와_셀_수식_계산/src/pipeline.py) · [검산 기록과 대상 칸](./10주차_시트와_셀_수식_계산/결과예시/week10.json) |
| [11 편집 제안](./11주차_AI_에이전트와_문서_편집/README.md) | 10주차에서 확인한 빈칸에 출처가 있는 값만 제안한다. | [코드](./11주차_AI_에이전트와_문서_편집/src/pipeline.py) · [제안과 보류 이유](./11주차_AI_에이전트와_문서_편집/결과예시/week11.json) |
| [12 저장과 재검증](./12주차_RAG와_Univer_통합_실습/README.md) | 11주차 제안과 승인 대상을 다시 확인하고 사본을 저장한 뒤 재검증한다. | [코드](./12주차_RAG와_Univer_통합_실습/src/pipeline.py) · [정산표 사본과 실패 사례](./12주차_RAG와_Univer_통합_실습/결과예시/week12.json) |

## 내 실험 이어가기

- 매주 `src/pipeline.py`의 `run(history)`가 실행된다. `history[6]["validated"]`는 실제로 읽은 6주차 파일의 `data.validated`다. 1주차 입력은 빈 사전이다.
- 기본 폴더는 `lab/runs/weekly/`다. `weekNN.json` 안의 `week`, `previous_sha256`, `sha256`은 같은 실험의 결과가 순서대로 이어졌는지 확인하는 값이다. `data`에는 해당 주차가 새로 만든 결과가 담긴다.
- 같은 결과로 다시 실행하면 기존 파일을 그대로 쓴다. 파일이 손상됐거나 다른 실험이 섞이면 멈춘다. 앞 단계의 입력이나 코드를 바꿨다면 `--through`와 새 `--run-dir`를 함께 사용한다. 해시는 실험 경로를 대조하는 용도다. 코드 버전과 실험 목적은 [기록지](../lab/실험기록.md)에 별도로 남긴다.
- 노트북의 `RUN_DIR = None`은 제공된 예시를 가리킨다. 내 결과를 쓰려면 `RUN_DIR = course / "lab/runs/weekly"`처럼 변경한다. 노트북에서 작성한 함수를 다음 주에도 쓰려면 해당 주의 `src/`에 반영하고 새 폴더에 재실행한다. 코드 수정 뒤에는 커널을 재시작한다.

### 앞 단계가 결과에 미치는 영향 확인하기

[7주차 재검색 실습](./07주차_Agentic_RAG와_인용_검증/notebooks/03_repair_query.ipynb) 뒤에 아래 셀을 추가한다. 6주차에서 승인자 관계를 모두 보류한 상황을 메모리에서만 재현한다.

```python
from copy import deepcopy
from rag_lab.weekly import load_pipeline, study

_, inputs = study(7)
experiment = deepcopy(inputs)
experiment[6]["validated"] = [
    row for row in inputs[6]["validated"] if row["relation"] != "승인자"
]
for week in range(7, 13):
    experiment[week] = load_pipeline(week).run(experiment)

print(experiment[8]["answers"]["Q02"])
print(experiment[12]["changed_cells"])
assert experiment[12]["workbook"] == experiment[9]["workbook"]
```

Q02가 `review`로 남고 정산표 변경은 0칸이다. 이때 K만 늘려도 승인자 값을 자동으로 쓸 수 없는 이유를 설명해 본다.

## 결과 읽기

기본 예시에서 3주차는 문자 벡터 검색을 선택한다. Q02의 첫 세 후보에 D01은 있지만 D02가 빠진다. 7주차 C는 ‘분실확인서 승인자’로 다시 검색한다. 8주차는 아래와 같이 개발 질문 다섯 개에서 결과를 집계한다.

| 구성 | 근거·보류 검사 통과 | 검색 호출 합계 |
|---|---:|---:|
| A 일반 검색 | 2/5 | 5 |
| B 그래프 검색 | 5/5 | 5 |
| C 일반 검색과 추가 검색 | 5/5 | 9 |
| D 경로 선택과 추가 검색 | 5/5 | 6 |

이 예시에서는 통과 수와 오류 수가 같을 때 호출이 적은 B를 채택한다. 호출 수는 검색 함수의 실행 횟수다. 그래프 색인 비용과 지연 시간은 별도 측정이 필요하다. 3~7주차는 작은 규정 표와 검토한 주석으로 검색·추론을 구성한 교육용 실험이다. AutoRAG 전체 최적화, Microsoft GraphRAG의 모델 기반 인덱싱, 상용 모델 성능 평가는 각 실습서의 선택 과정으로 남겨 둔다.

[최종 사본](./12주차_RAG와_Univer_통합_실습/결과예시/week12.json)의 `data.workbook.sheets.claims.cellData`를 [최초 정산표](./09주차_Univer_아키텍처와_문서_모델/출장정산.json)와 비교한다. 표의 주소는 1부터, JSON의 행과 열은 0부터 센다.

| 건 | E 제출서류 | F 승인자 | G 근거 |
|---|---|---|---|
| C-01 국내 | 분실확인서 | 소속 부서장 | D01,D02 |
| C-02 해외 | 현지 업체의 재발급 확인서 | 해외사업팀장 | D04,D05 |

D06의 재무팀은 지급 담당이다. Q05의 택시비 한도는 자료에 없어 입력하지 않는다. 12주차는 **모의 승인**을 사용해 JSON 사본만 변경한다. `data.scenarios`에서 거절, 중복 요청, 행 이동, 근거 누락 시 변경된 칸 수를 확인한다.

## Univer 엔진으로 재검증

선택 실습이다. Node.js와 npm이 있는 환경에서 [10주차 엔진 코드](./10주차_시트와_셀_수식_계산/check_formula.mjs)와 [12주차 검증 코드](./12주차_RAG와_Univer_통합_실습/check_weekly_univer.mjs)를 실행한다. 먼저 기본 경로로 `--through 12`를 완료한다. 아래는 Linux 서버와 Windows CMD 공통 명령이다. 패키지는 10주차 폴더의 `node_modules/`에 설치한다.

```sh
npm install --prefix "02_주차별_실습개발/10주차_시트와_셀_수식_계산" --ignore-scripts --no-save --package-lock=false --no-audit --no-fund @univerjs/core@1.6.3 @univerjs/engine-render@1.6.3 @univerjs/engine-formula@1.6.3 @univerjs/docs@1.6.3 @univerjs/sheets@1.6.3 @univerjs/sheets-formula@1.6.3 @univerjs/sheets-numfmt@1.6.3
node "02_주차별_실습개발/12주차_RAG와_Univer_통합_실습/check_weekly_univer.mjs" lab/runs/weekly
```

기본 Python 경로는 두 청구액을 직접 더해 검산한다. 위 선택 실험은 실제 엔진에서 `D4` 수식 결과가 `120000 → 122000 → 120000`으로 바뀌는지 확인하고, 두 제안을 반영한 스냅샷을 다시 연다. 검증 범위는 메모리 안의 Univer 문서와 JSON 왕복이다. 실제 업무 파일, 엑셀 변환, 외부 서버 배포는 포함하지 않는다.

## 최종 평가를 분리하기

기본 실행은 개발 질문 Q01~Q05를 재사용한다. 8주차 구성과 채점 기준을 확정한 뒤 새 평가를 할 때만 `--holdout`을 사용한다. Linux에서는 `python3 -m rag_lab.weekly --holdout`, CMD에서는 `python -m rag_lab.weekly --holdout`을 실행한다. 별도 실험 경로라면 같은 `--run-dir`를 준다.

8주차에 선택한 이름을 고정하고 T 문항 10개에 A~D를 실행해 같은 실행 폴더의 `holdout.json`에 별도로 쓴다. 9~12주차의 입력은 변경하지 않는다. 평가 결과를 보고 설정을 수정했다면 새 문항을 준비한다. [자동 검사](../tests/test_weekly.py)는 최종 평가를 열지 않고 작은 연습 문항으로 이 동작을 검증한다.
