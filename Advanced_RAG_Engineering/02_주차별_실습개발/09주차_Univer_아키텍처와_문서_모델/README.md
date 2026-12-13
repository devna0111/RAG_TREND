# 9주차 · Univer 아키텍처와 문서 모델

## 누적 프로젝트 · 세 질문을 두 정산 건에 연결하기

[실행 코드](./src/pipeline.py)의 `run(history)`는 [초기 정산표](./출장정산.json)를 열고 8주차에서 선택한 방식의 **실제 답변**을 질문별로 읽는다. `match_citations`는 인용문을 1주차 원문과 대조해 6주차에서 검증한 사실을 붙인다. `link_requests`는 사용자가 지정했다고 가정한 건 ID와 열을 각 질문에 연결한다. 검색을 다시 실행하지 않는다.

| 질문 | 정산 건과 요청 | 다음 단계에서 유의할 점 |
|---|---|---|
| Q02 | C-01 국내 건의 E~G열 | 서류와 승인자 근거를 각각 확인한다. |
| Q03 | C-02 해외 건의 E~G열 | 답변에 포함된 지급 담당은 별도 역할이다. |
| Q05 | C-01 국내 건의 D열 | 하루 한도 근거가 없어도 요청을 기록한다. 청구액은 한도로 쓸 수 없다. |

과정 폴더 `Advanced_RAG_Engineering`에서 Linux Bash는 `python3 -m rag_lab.weekly --through 09`, Windows CMD는 `python -m rag_lab.weekly --through 09`로 실행한다. [저장 예시](./결과예시/week09.json)의 `data.requests`에 질문별 상태·인용·사실이 있고 `data.workbook`은 초기 입력 그대로다. 10주차에서는 행 번호와 금액을 대조한 뒤 이 표의 사본으로 검산한다.

| 순서 | 직접 해 볼 일 |
|---|---|
| [01 · 문서와 시트 식별](./notebooks/01_workbook_identity.ipynb) | 탭을 추가하고 이름을 바꿔도 같은 시트를 찾는다. |
| [02 · 빈칸의 종류](./notebooks/02_sparse_cells.ipynb) | 없는 키, 0, 수식, 서식만 남은 셀을 비교한다. |
| [03 · 정산 건 조회](./notebooks/03_claim_lookup.ipynb) | 행을 정렬하고 건 ID가 중복되거나 누락됐을 때 중단한다. |
| [04 · 인용 연결](./notebooks/04_citation_join.ipynb) | ID가 맞고 문장이 다른 인용을 찾아낸다. |
| [05 · 요청별 인계](./notebooks/05_request_handoff.ipynb) | 같은 건의 두 요청을 모두 남기고 검색 장애를 재현한다. |

[프로젝트 실행 안내](../README.md)　·　[표의 행과 열을 읽는 주제별 실습](../../01_주제별_개념학습/10_Multimodal_RAG/실습/01_table_cells.ipynb)　·　[한 건을 별도로 연습하는 따라쓰기](./따라쓰기.ipynb)

← [8주차](../08주차_통합_평가와_기술_선정/README.md)　·　[전체 학습계획](../../학습계획.md)　·　[공통 원문과 질문](../../학습계획.md#공통-실습-자료)　·　[10주차](../10주차_시트와_셀_수식_계산/README.md) →

> **질문에 답한 뒤 “이 내용을 출장 정산표에 채워 줘”라는 요청을 받았다. 그 정산표와 수정할 행은 무엇으로 찾을까?**

8주차에 고른 검색 방식은 규정을 찾는다. 이번 주에는 편집기가 다루는 업무 데이터를 읽는다. [출장정산.json](./출장정산.json) 한 개로 시작한다. 앞 주차를 건너뛰었다면 [공통 원문 D01~D06](../../학습계획.md#공통-실습-자료)을 먼저 읽는다.

## 17회차 · 화면의 셀을 JSON에서 찾기

**첫 10분** · `Advanced_RAG_Engineering`에서 Linux는 `python3`, Windows CMD는 `python`을 실행한다. `>>>`가 보이면 아래 코드를 입력한다. [load_workbook](../../rag_lab/workbook.py)이 정산표를 읽는다. 추가 패키지나 API 키는 필요 없다.

```python
from rag_lab.workbook import load_workbook

book = load_workbook()
sheet = book["sheets"]["claims"]
cells = sheet["cellData"]
print(book["id"])
print(sheet["name"])
print(cells["1"]["0"]["v"])
print(cells["1"]["3"]["v"])
print(cells["3"]["3"]["f"])
```

**확인할 값** · 위에서부터 `travel-demo`, `출장정산`, `C-01`, `48000`, `=SUM(D2:D3)`가 나온다. D4에 계산 결과가 없어도 수식은 읽을 수 있다. 이 입력은 문서를 처음 만들 때 전달하는 `Partial<IWorkbookData>` 형태로, 저장 후에는 기본 설정과 리소스가 추가될 수 있다.

[시트 자료형](../../[학습참고]/univer/packages/core/src/sheets/typedef.ts)에서 아래 항목을 찾는다. 숫자로 된 키는 행과 열 모두 0에서 시작한다. 표의 첫 행에 제목이 있으므로 첫 번째 정산 건은 화면의 2행이다.

| 찾을 것 | 예제의 위치 | 의미 |
|---|---|---|
| 통합 문서 | `id` → `travel-demo` | 여러 시트를 묶는 문서 하나를 식별한다. |
| 시트 순서와 데이터 | `sheetOrder[0]` → `claims` → `sheets.claims` | 탭의 표시 순서와 실제 시트 데이터를 연결한다. |
| 업무 대상 | `A2` → `cellData[1][0].v` → `C-01` | 정렬로 행 번호가 달라져도 같은 정산 건을 다시 찾는 단서다. |
| 청구액 | `D2` → `cellData[1][3].v` | 합산할 숫자다. |
| 승인자 | `F2` → `cellData[1][5]` | 처음에는 이 키가 없다. 이 예제에서는 비어 있는 칸이다. |
| 규정의 근거 | `D01`, `D02` | 검색 시스템의 문서 ID다. 편집기에는 `G2`에 기록할 예정이다. |

**직접 풀기** · 해외 출장의 건 ID와 금액을 찾고, 문서 D02와 셀 D2가 가리키는 내용을 각각 한 문장으로 쓴다. 숫자만 보고 규정 ID를 셀 주소로 변환하면 어떤 문제가 생길까?

<details>
<summary>풀이 확인</summary>

`cellData[2][0].v`는 C-02, `cellData[2][3].v`는 72000이다. 문서 D02는 분실확인서 승인자를 설명한다. 셀 D2의 48000은 국내 출장 한 건의 청구액이므로 승인자와 관련이 없다. 도구 입력에서도 문서 ID와 셀 범위를 별도 필드로 둔다.

</details>

## 18회차 · 편집기 생성부터 저장까지 추적하기

먼저 [오픈소스 시작 예제](../../[학습참고]/univer/README.md#quick-start)에서 `createUniver`에 어떤 프리셋을 넣고 `univerAPI`를 받는지 본다. 프리셋은 필요한 플러그인을 묶어 준다. Facade는 앱이 이 기능을 호출하는 공개 API다. 아래 순서로 구현을 읽는다.

| 순서 | 열어 볼 코드 | 확인할 동작 |
|---|---|---|
| 1 | [FUniverSheetsMixin.createWorkbook](../../[학습참고]/univer/packages/sheets/src/facade/f-univer.ts) | 입력 데이터로 `UNIVER_SHEET` 유형의 문서를 만들고 `FWorkbook`을 돌려준다. |
| 2 | [Workbook](../../[학습참고]/univer/packages/core/src/sheets/workbook.ts) | 입력과 기본 설정을 합쳐 문서 상태를 초기화한다. |
| 3 | [FWorkbook.getSheetBySheetId, save](../../[학습참고]/univer/packages/sheets/src/facade/f-workbook.ts) | ID로 시트를 찾는다. 없는 ID면 `null`을 받는다. `save()`는 리소스 로더를 호출한다. |
| 4 | [ResourceLoaderService.saveUnit](../../[학습참고]/univer/packages/core/src/services/resource-loader/resource-loader.service.ts) | 현재 스냅샷을 복제하고 리소스를 붙여 반환한다. 결과를 파일이나 DB에 보관하는 일은 호출한 앱이 맡는다. |

**시트 이름만 바꿔 보기** · 17회차와 같은 Python 창에서 이름을 바꾸고 JSON 문자열로 저장했다가 다시 읽는다. 새 창을 열었다면 17회차 코드를 먼저 실행한다.

```python
import json

sheet["name"] = "12월 출장정산"
restored = json.loads(json.dumps(book, ensure_ascii=False))["sheets"]["claims"]
print(restored["name"], restored["id"], restored["cellData"]["1"]["0"]["v"])
print(load_workbook()["sheets"]["claims"]["name"])
```

첫 줄은 `12월 출장정산 claims C-01`이다. 시트 ID와 건 ID가 그대로인지 확인한다. 두 번째 줄은 원본 파일에서 읽은 `출장정산`이다. `exit()`로 터미널에 돌아간다.

**선택 실습 · 브라우저에서 열기** · 별도 Vite 프로젝트에서 위 시작 예제로 편집기를 만든다. 패키지 버전을 맞추고 [예제 파일](./출장정산.json)을 프로젝트의 `public/출장정산.json`에 복사한다. 시작 예제의 마지막 `univerAPI.createWorkbook({})` 한 줄을 아래 코드로 교체한다. 이후 주차의 브라우저 예제도 이 모듈 안에서 이어서 실행한다.

```javascript
const response = await fetch('/출장정산.json')
if (!response.ok) throw new Error('정산표 입력을 읽지 못했습니다.')
const workbook = univerAPI.createWorkbook(await response.json())
const sheet = workbook.getSheetBySheetId('claims')
if (!sheet) throw new Error('정산 시트를 찾지 못했습니다.')
console.log(sheet.getRange('A2:D2').getValues())
const snapshot = workbook.save()
console.log(snapshot.id, snapshot.sheetOrder)
```

**비교해 볼 두 저장소** · [Univer](../../[학습참고]/univer/README.md#scope-and-licensing)에서 값과 수식을 처리하는 편집기 코드를 찾는다. [Univer Workspace](../../[학습참고]/univer-workspace/README.md)에서는 작업 사본을 검토하고 합치는 흐름을 찾는다. Workspace의 문서 작업 사본을 `Worktree`라고 부른다. 11주차에 이 동작을 직접 추적한다.

**문서까지 확장해 보기** · 정산표 옆에 사유서를 둔다면 [IDocumentData](../../[학습참고]/univer/packages/core/src/types/interfaces/i-document-data.ts)의 `body.dataStream`과 시트의 `cellData`를 비교한다. 셀 주소로 표시할 수 없는 사유서의 근거 위치를 어떻게 남길지 적어 본다.

- [ ] C-01과 C-02의 금액을 화면 주소와 JSON 위치로 각각 찾았다.
- [ ] 시트 이름을 바꾼 뒤에도 유지되는 ID를 확인했다.
- [ ] 입력 JSON, 편집 중인 문서, 저장할 스냅샷, 실제 엑셀 파일의 차이를 설명했다.

**다음 주에 가져갈 것** · A2, D2, D3, D4, F2의 주소 대응표와 초기 정산표를 준비한다. SDK를 실행했다면 반환된 스냅샷에서 입력과 달라진 필드를 하나 기록한다.

[다음 주 · 시트와 셀, 수식 계산](../10주차_시트와_셀_수식_계산/README.md) →
