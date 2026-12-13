# 10주차 · 시트와 셀, 수식 계산

## 누적 프로젝트 · 금액을 바꿔 검산하고 원래 표로 되돌리기

[실행 코드](./src/pipeline.py)의 `run(history)`는 9주차 정산표와 요청을 받아 Q02의 건 ID로 청구액을 찾는다. `rehearse_amount_change`는 사본에서 그 금액을 2,000원 늘렸다가 복원한다. `check_total`은 매번 D4의 수식을 확인하고 D2와 D3의 정수 금액을 직접 더한다. 수식이 사라지거나 기존 계산값이 기대값과 다르면 중단한다.

과정 폴더 `Advanced_RAG_Engineering`에서 Linux Bash는 `python3 -m rag_lab.weekly --through 10`, Windows CMD는 `python -m rag_lab.weekly --through 10`으로 실행한다. [저장 예시](./결과예시/week10.json)의 `data.formula_trials`에서 **120,000원 → 122,000원 → 120,000원**을 확인한다. 이 수치는 Python 검산값이다. 실제 엔진 실행은 아래 20회차에서 별도로 다룬다.

11주차에 전달하는 `data.workbook`은 원래 금액으로 복원한 사본이다. `data.targets`는 각 범위의 값 배열과 이미 존재하는 셀 주소를 담는다. Q05의 D2는 조회한 주소이고 쓰기 권한은 이후에 판정한다.

| 순서 | 직접 해 볼 일 |
|---|---|
| [01 · A1 좌표 변환](./notebooks/01_a1_coordinates.ipynb) | AA열의 번호를 계산하고 경계 밖 주소를 구별한다. |
| [02 · 범위와 값 배열](./notebooks/02_range_values.ipynb) | A2:D3을 읽고 값이 없는 중간 칸도 제자리에 둔다. |
| [03 · 수식과 계산값](./notebooks/03_formula_and_cache.ipynb) | 합계가 같아도 수식이 사라지거나 입력 금액이 바뀐 경우를 잡는다. |
| [04 · 변경과 복원](./notebooks/04_restore_amount.ipynb) | 얕은 복사로 원본이 달라지는 실수를 재현하고 해외 건도 검산한다. |
| [05 · 편집 대상 조회](./notebooks/05_target_inspection.ipynb) | E~G열의 수식과 서식을 확인하고 정렬 후 범위를 다시 찾는다. |

[프로젝트 실행 안내](../README.md)　·　[표 근거로 답하는 주제별 실습](../../01_주제별_개념학습/10_Multimodal_RAG/실습/05_table_answers.ipynb)　·　[실제 엔진에서 재검증](../README.md#univer-엔진으로-재검증)

← [9주차](../09주차_Univer_아키텍처와_문서_모델/README.md)　·　[전체 학습계획](../../학습계획.md)　·　[공통 원문과 질문](../../학습계획.md#공통-실습-자료)　·　[11주차](../11주차_AI_에이전트와_문서_편집/README.md) →

> **정산표에 120,000원이 보인다. 숫자만 복사해도 같은 문서라고 볼 수 있을까?**

지난주 [출장정산.json](../09주차_Univer_아키텍처와_문서_모델/출장정산.json)을 다시 연다. 이번 주의 목표는 `D4`에 보이는 숫자, 그 숫자를 만든 수식, 다음 수정 때 다시 계산되는 동작을 따로 확인하는 것이다.

## 19회차 · 셀 하나와 여러 셀을 구분해서 읽기

[시트 API](../../[학습참고]/univer/packages/sheets/src/facade/f-worksheet.ts)의 `getRange`는 `'D2'` 같은 주소와 0부터 세는 숫자 좌표를 모두 받는다. [범위 API](../../[학습참고]/univer/packages/sheets/src/facade/f-range.ts)에서 `getValue`, `getValues`, `getFormula`, `getFormulas`를 나란히 읽는다.

| 목적 | 호출 | 초기 상태에서 확인할 것 |
|---|---|---|
| 한 건의 금액 | `sheet.getRange('D2').getValue()` | 숫자 `48000` |
| 두 건의 입력 | `sheet.getRange(1, 0, 2, 4).getValues()` | `A2:D3`과 같은 2행 4열 배열 |
| 합계의 계산식 | `sheet.getRange('D4').getFormula()` | 문자열 `=SUM(D2:D3)` |
| 합계의 현재 값 | `sheet.getRange('D4').getValue()` | 계산이 반영되면 숫자 `120000` |
| 근거를 보여 줄 위치 | `sheet.getRange('E2:G2').activate()` | 브라우저에서 범위를 선택한다. 값을 쓰는 동작과 구분한다. |

**Python으로 검산하기** · `Advanced_RAG_Engineering`에서 Linux는 `python3`, Windows CMD는 `python`을 실행한다. `>>>`가 보이면 아래 코드를 입력하고 마지막에 빈 줄을 한 번 입력한다. 두 청구액을 직접 더해 수식 엔진의 결과와 비교할 기대값을 만든다.

```python
from rag_lab.workbook import load_workbook

cells = load_workbook()["sheets"]["claims"]["cellData"]
original = cells["1"]["3"]["v"]
other = cells["2"]["3"]["v"]
print("D2", "D3", "D4 수식", "기대값")
for amount in (original, 50000, original):
    cells["1"]["3"]["v"] = amount
    print(amount, other, cells["3"]["3"]["f"], amount + other)
```

기대값이 `120000 → 122000 → 120000`으로 바뀌는지 확인하고 `exit()`로 터미널에 돌아간다. 이 단계에서는 원본 파일을 수정하거나 Univer 엔진을 실행하지 않는다.

**생각해 볼 문제** · D4를 숫자 120000으로 덮어쓴 다음 D2를 50000으로 바꾸면 어떤 검사에서 오류가 드러날까? 최초 합계만 확인하면 통과한다. 수식 문자열을 확인하거나 입력값을 바꿔 다시 계산하면 실패한다.

## 20회차 · 수정이 계산 결과에 반영되는 순간 확인하기

[실행 예제 check_formula.mjs](./check_formula.mjs)를 연다. 맨 아래 `checkClaimFormula()`부터 읽는다. `createSpreadsheetEngine()`은 화면 없이 계산할 플러그인을 등록한다. `verifyTotal()`은 계산 결과를 기다린 후 수식과 숫자를 독립적으로 비교한다.

**선택 실습 · 실제 수식 엔진** · [공식 Node.js 가이드](https://docs.univer.ai/guides/sheets/getting-started/node)의 공개 플러그인만 사용한다. 아래 예제는 Node.js 22.20.0과 `@univerjs/*` 1.6.3 기준이다. 로컬 `dev` 소스를 빌드하는 단계와 구분한다. 처음에는 npm 패키지를 읽을 수 있는 환경과 비어 있는 실습 폴더가 필요하다.

**Linux 서버에서 준비**

```bash
mkdir -p lab/univer
cp "02_주차별_실습개발/09주차_Univer_아키텍처와_문서_모델/출장정산.json" lab/univer/
cp "02_주차별_실습개발/10주차_시트와_셀_수식_계산/check_formula.mjs" lab/univer/
```

**Windows CMD에서 준비**

```bat
mkdir lab\univer
copy "02_주차별_실습개발\09주차_Univer_아키텍처와_문서_모델\출장정산.json" "lab\univer"
copy "02_주차별_실습개발\10주차_시트와_셀_수식_계산\check_formula.mjs" "lab\univer"
```

**두 환경 공통** · 위에서 내 환경에 맞는 준비 단계만 실행한다. 두 파일이 `lab/univer`에 있는지 확인하고 `Advanced_RAG_Engineering`에서 다음 명령을 한 줄씩 실행한다.

```sh
npm install --prefix ./lab/univer --ignore-scripts --no-audit --no-fund @univerjs/core@1.6.3 @univerjs/engine-render@1.6.3 @univerjs/engine-formula@1.6.3 @univerjs/docs@1.6.3 @univerjs/sheets@1.6.3 @univerjs/sheets-formula@1.6.3 @univerjs/sheets-numfmt@1.6.3
node ./lab/univer/check_formula.mjs
```

다시 실행할 때는 마지막 줄만 실행한다. 예제는 복사한 JSON을 읽고 메모리에서만 변경한다. 합계가 다르거나 대기 시간이 10초를 넘으면 오류를 표시한다. 실습 중 파일을 수정했다면 새 폴더에 초기 자료를 복사해 비교한다.

| 순서 | D2 | D3 | D4 수식 | 기대값 | SDK 실측 |
|---|---:|---:|---|---:|---|
| 불러오기 | 48000 | 72000 | `=SUM(D2:D3)` | 120000 | |
| 국내 금액만 변경 | 50000 | 72000 | `=SUM(D2:D3)` | 122000 | |
| 복원 | 48000 | 72000 | `=SUM(D2:D3)` | 120000 | |

### 코드에서 확인할 세 지점

1. [FRange.setValues](../../[학습참고]/univer/packages/sheets/src/facade/f-range.ts)가 전달받은 표를 명령에 맞게 바꾼 뒤 문서 ID, 시트 ID, 대상 범위, 값을 넘긴다. 11주차의 `E2:G2`는 1행 3열이므로 `[[서류, 승인자, 근거]]`가 된다.
2. [SetRangeValuesCommand](../../[학습참고]/univer/packages/sheets/src/commands/commands/set-range-values.command.ts)가 대상과 실행 취소 정보를 준비한다. [SetRangeValuesMutation](../../[학습참고]/univer/packages/sheets/src/commands/mutations/set-range-values.mutation.ts)이 셀 데이터를 바꾼다. `setValues`는 범위 객체를 돌려주므로 변경 여부는 셀을 다시 읽어 확인한다.
3. [FFormula.onCalculationResultApplied](../../[학습참고]/univer/packages/engine-formula/src/facade/f-formula.ts)는 이미 진행 중인 계산이 반영될 때까지 기다린다. 강제로 재계산하지 않으며 내부 실패 때 이전 값이 남을 수 있다. 대기가 끝난 후 기대값과 실제 값을 대조한다.

**고장 내 보기** · 실습용 복사본에서 D4의 `{"f": "=SUM(D2:D3)"}`를 `{"v": 120000}`으로 교체한다. 예제가 어느 검사에서 멈추는지 기록하고 원래 수식으로 되돌린다. 계산하지 못한 경우는 빈칸이나 0으로 채우지 말고 실패로 적는다.

- [ ] `A2:D3`의 두 번째 행이 어느 정산 건인지 설명했다.
- [ ] 수동 계산과 실제 엔진 실행을 구분해 표에 기록했다.
- [ ] 변하지 않아야 하는 수식과 바뀌어야 하는 숫자를 각각 검증했다.

**다음 주에 가져갈 것** · 초기 상태로 복원한 표와 수정 허용 범위를 준비한다. 다음 작업에서는 E~G열에만 값을 제안하고 A~D열과 합계 행은 그대로 유지한다.

[다음 주 · AI 에이전트와 문서 편집](../11주차_AI_에이전트와_문서_편집/README.md) →
