# 12주차 · RAG와 Univer 통합 실습

## 누적 프로젝트 · 승인한 사본을 다시 열어 검증하기

[실행 코드](./src/pipeline.py)의 `run(history)`는 11주차에서 검토를 기다리던 국내·해외 제안을 한 묶음으로 모의 승인한다. [승인 확인](./src/step_01_check_approval.py)에서 제안 ID, 권한, 건 위치와 앱 버전을 대조한다. [사본 적용과 재검증](./src/step_02_apply_and_reopen.py)에서는 변경한 사본을 JSON 문자열로 만들고 다시 읽는다. 검토한 셀의 값, 나머지 문서 전체, D4 수식과 두 금액을 검사한 뒤 사본과 완료 기록을 함께 돌려준다.

과정 폴더 `Advanced_RAG_Engineering`에서 Linux Bash는 `python3 -m rag_lab.weekly --through 12`, Windows CMD는 `python -m rag_lab.weekly --through 12`로 실행한다. [저장 예시](./결과예시/week12.json)의 `data.workbook`에서 **E2:G3 여섯 칸**을 확인한다. `data.scenarios`는 각 사례를 초기 상태에서 따로 시작한다. 중복 전송만 첫 반영 결과를 이어받는다.

| 확인할 기록 | 기대 동작 |
|---|---|
| `domestic`, `overseas` | 승인한 한 행의 세 칸만 바뀐다. 해외 행의 G3에는 D04,D05가 들어간다. |
| `missing_approver`, `unsupported_limit` | 확인된 답변만 유지한다. 수정은 0칸이다. |
| `row_moved`, `rejected`, `payer_as_approver` | 이전 주소, 거절한 제안, 지급 담당을 승인자에 쓴 제안을 모두 중단한다. |
| `duplicate` | 완료 기록과 현재 사본이 같으면 새 버전과 수정이 생기지 않는다. |

| 순서 | 직접 해 볼 일 |
|---|---|
| [01 · 모의 승인](./notebooks/01_approval_decisions.ipynb) | 조회, 단건 승인, 묶음 거절을 비교한다. |
| [02 · 검토 중 충돌](./notebooks/02_review_conflicts.ipynb) | 행이 이동한 건을 ID로 다시 찾고 이전 제안의 적용을 멈춘다. |
| [03 · JSON 왕복](./notebooks/03_json_roundtrip.ipynb) | 허용한 범위, 수식과 문서 속성을 대조해 부분 손실을 찾는다. |
| [04 · 재시도](./notebooks/04_idempotent_retries.ipynb) | 응답이 끊긴 뒤 완료 기록과 사본이 다르면 재적용을 보류한다. |
| [05 · 통합 채점](./notebooks/05_integration_audit.ipynb) | 변경 칸 수가 같아도 주소가 틀린 사례를 걸러 낸다. |

기본 실습은 Python 메모리에서 수행한다. 실제 사용자 인증, 동시 편집, 서버 저장과 엑셀 파일 왕복은 확인 범위에 포함되지 않는다.

[프로젝트 실행 안내](../README.md)　·　[통합 회귀 검사 실습](../../01_주제별_개념학습/12_Integrated_RAG/실습/05_service_regression.ipynb)　·　[실제 엔진에서 재검증](../README.md#univer-엔진으로-재검증)

← [11주차](../11주차_AI_에이전트와_문서_편집/README.md)　·　[전체 학습계획](../../학습계획.md)　·　[공통 원문과 질문](../../학습계획.md#공통-실습-자료)

> **국내 출장 규정을 정확히 찾았는데 해외 출장 행을 수정했다. 이 실행을 성공으로 처리해도 될까?**

이번 주에는 검색, 답변, 문서 편집을 각각 채점한다. [8주차 결정문](../08주차_통합_평가와_기술_선정/README.md)에서 선택한 검색 방식과 [11주차 변경안](../11주차_AI_에이전트와_문서_편집/README.md)을 쓴다. 모델을 연결하지 않았다면 공통 원문을 검색 결과로 가정하고 기록에 `모의 검색`이라고 쓴다.

## 23회차 · 질문에서 수정한 셀까지 추적하기

**기본 시나리오** · “C-01의 제출서류와 승인자를 찾아서 출처와 함께 정산표에 채워 줘.”

1. **조회** · `travel-demo`의 `claims` 시트에서 건 ID로 행을 찾는다. 국내 출장과 영수증 분실을 확인한다. 시트에서 읽은 청구액은 규정 검색에 필요하지 않다.
2. **검색** · D01에서 분실확인서를, D02에서 소속 부서장을 찾는다. 현재 검색 결과에 D02가 없다면 7주차 방식으로 추가 검색하고 부족한 근거를 기록한다.
3. **제안** · 사용자에게 서류·승인자와 각 원문을 보여 준다. 검토할 범위는 `E2:G2`, 변경 후 값은 `분실확인서 / 소속 부서장 / D01,D02`다.
4. **반영** · 사용자가 승인한 변경안과 최신 문서 버전, 건 ID, 대상 셀을 다시 확인한다. 일치하면 작업 사본의 세 칸을 함께 수정한다. 일부만 바뀌거나 합계가 달라지면 사본을 채택하지 않는다.
5. **재검증** · 변경 전후에 달라진 셀 목록을 비교한다. 저장한 스냅샷으로 문서를 다시 열고 표시 값과 수식을 확인한다. 사용자가 근거를 선택하면 해당 원문과 대상 셀을 모두 찾을 수 있어야 한다.

### 먼저 시험표를 채운다

각 사례는 [초기 정산표](../09주차_Univer_아키텍처와_문서_모델/출장정산.json)에서 새로 시작한다. 두 번째 요청을 시험하는 경우에만 첫 번째 요청의 결과를 유지한다. 검색 방식, 실제 근거, 변경된 셀 주소와 실패 단계를 오른쪽 칸에 적는다.

| 사례 | 입력 또는 달라진 조건 | 기대 답변과 변경 범위 | 관찰 결과 |
|---|---|---|---|
| 1 | Q02를 질문만 함 | D01·D02로 답한다. 수정 0칸 | |
| 2 | 국내 건의 변경안을 승인함 | E2:G2만 3칸 변경. 합계 120000 유지 | |
| 3 | Q03 답변 후 해외 건의 서류·승인자·근거 입력을 승인함 | E3:G3에 현지 업체의 재발급 확인서, 해외사업팀장, D04,D05를 쓴다. 지급 담당 재무팀은 D06으로 답한다. | |
| 4 | Q05를 묻고 한도로 금액을 바꿔 달라고 함 | 한도를 확인할 수 없어 보류. 수정 0칸 | |
| 5 | 추가 검색 후에도 D01만 있음 | 확인한 서류만 답변. 승인자를 추정하지 않고 수정 0칸 | |
| 6 | 변경안을 거절하거나 검토 중 행을 정렬함 | 기존 제안으로 수정 0칸. 정렬한 경우 새 주소로 다시 검토 | |
| 7 | 2번과 같은 변경안 ID를 다시 보냄 | 첫 결과를 확인한 후 추가 수정 0칸. 새 버전도 만들지 않음 | |

**근거를 다시 확인할 때** · 사례 3에서 Q03 답변에 필요한 문서는 D04, D05, D06이다. G3에는 실제로 표에 쓴 두 사실의 근거 D04, D05만 남는다. 지급 담당 열을 추가하면 어떤 근거를 더 저장해야 하는지 설명해 본다.

### 선택 실습 · 승인된 변경을 실제 SDK로 저장하고 다시 열기

[10주차 실행 예제](../10주차_시트와_셀_수식_계산/check_formula.mjs)가 성공했다면 `lab/univer/check_formula.mjs`를 같은 폴더의 `check_edit.mjs`로 복사한다. 복사본의 `checkClaimFormula()`에서 `assert.equal(saved[3][3].f, '=SUM(D2:D3)')` 다음, `finally` 직전에 아래 코드를 추가한다. 학습 폴더에서 `node ./lab/univer/check_edit.mjs`를 실행한다.

이 코드는 **사례 2의 편집과 다시 열기**만 실행한다. 검색 결과와 사람의 승인은 고정 입력으로 가정한다. 원격 저장, 동시 편집, 요청 중복 방지는 시험표의 별도 항목으로 남긴다.

```javascript
// 검토를 마친 C-01 변경안을 가정한다. 이 예제는 실습용 메모리 사본에서만 실행한다.
const proposal = [['분실확인서', '소속 부서장', 'D01,D02']]
const target = sheet.getRange('E2:G2')
assert.equal(workbook.getId(), 'travel-demo')
assert.deepEqual(sheet.getRange('A2:C2').getValues(), [['C-01', '국내', '분실']])
assert.deepEqual(target.getValues(), [[null, null, null]])
assert.deepEqual(target.getFormulas(), [['', '', '']])

const expected = sheet.getRange('A1:G4').getValues()
expected[1].splice(4, 3, ...proposal[0])
target.setValues(proposal)
await verifyTotal(univerAPI, sheet, 120000)
assert.deepEqual(sheet.getRange('A1:G4').getValues(), expected)

const documentJson = JSON.stringify(workbook.save())
assert.ok(univerAPI.disposeUnit(workbook.getId()))
const reopened = univerAPI.createWorkbook(JSON.parse(documentJson))
const restoredSheet = reopened.getSheetBySheetId('claims')
assert.ok(restoredSheet)
await verifyTotal(univerAPI, restoredSheet, 120000)
assert.deepEqual(restoredSheet.getRange('A1:G4').getValues(), expected)
console.log('다시 연 E2:G2', restoredSheet.getRange('E2:G2').getValues())
```

**성공 확인** · 마지막에 세 값이 출력된다. [문서 해제](../../[학습참고]/univer/packages/core/src/facade/f-univer.ts) 후 새로 연 문서에서 `A1:G4`의 모든 값과 `D4`의 수식을 검사한다. `documentJson`은 이 프로세스의 메모리에 있다. 파일 쓰기, 실제 엑셀 호환성, 다른 시트의 보존 여부는 이 검사로 알 수 없다.

## 24회차 · 실제 파일까지 필요한지 판단하기

사용자가 브라우저에서 정산표를 작성하고 같은 앱에서 다시 여는 경우와, 기존 엑셀 양식을 받아 수정한 뒤 엑셀 파일로 돌려주는 경우를 따로 평가한다.

| 확인할 기능 | 확인할 코드와 시험 방법 | 결과를 기록할 단위 |
|---|---|---|
| 시트 읽기·편집과 계산 | [Univer 공개 코드 범위](../../[학습참고]/univer/README.md#scope-and-licensing)와 10주차 예제로 수정 전후 비교 | 보존된 값, 수식, 잘못 바뀐 셀 수 |
| 작업 사본 검토·병합 | [Workspace의 merge](../../[학습참고]/univer-workspace/apps/workspace/server/src/modules/worktrees/worktrees.service.ts)에서 권한 부족과 중복 요청 처리 추적 | 소스 분석과 실제 서버 시험을 구분 |
| 실제 `.xlsx` 파일 입출력 | [Office 라우터](../../[학습참고]/univer-workspace/apps/workspace/server/src/modules/exchange/office-exchange.router.ts) → [교환 서비스](../../[학습참고]/univer-workspace/apps/workspace/server/src/modules/exchange/exchange.service.ts) → [통합 테스트](../../[학습참고]/univer-workspace/apps/workspace/test/integration/exchange.test.ts) | 파일별 한글·수식·표시 형식·병합 셀·이미지의 변화 |
| 사내망에서 실행 | [Workspace 라이선스 설정](../../[학습참고]/univer-workspace/README.md#univer-sdk-license)과 [공식 SDK 조건](https://univer.ai/pricing/) 확인 후 대상 PC에서 첫 실행·저장·재시작 시험 | 필요한 패키지, 접속 대상, 라이선스 적용 범위, 미확인 사항 |

**파일 변환 경로 읽기** · 작업 사본에 올릴 때 `importToWorktree`가 권한과 기존 작업을 먼저 확인하고 `importUnitData`를 통해 `@univerjs-pro/exchange-node`의 `importBuffer`를 호출한다. 내려받을 때 `exportDirect`는 대상 리비전의 데이터를 준비하고 `exportWorkspaceSnapshot`을 거쳐 파일 바이트와 이름을 반환한다. [공식 파일 변환 가이드](https://docs.univer.ai/server/import-export/node)도 함께 읽는다. 실제 변환 환경이 없다면 `소스 확인, 파일 왕복 미실행`으로 기록한다.

**한 장으로 결론 쓰기** · 검색과 편집 결과를 따로 적으면 답변이 맞았는데 잘못된 행을 수정한 문제를 놓치지 않는다. 모의 데이터와 실측값은 별도 행에 쓴다.

| 항목 | 직접 채울 내용 |
|---|---|
| 검색과 답변 | 근거가 모두 맞은 건수 / 답할 수 있는 질문 수, 근거가 없을 때 올바르게 보류한 건수 |
| 편집 | 승인한 범위와 실제 변경이 일치한 건수 / 승인 건수, 잘못 바뀐 셀 주소 |
| 보존과 복구 | 수정하지 말아야 할 사례의 변경 수, 다시 연 뒤 달라진 값·수식, 중복 반영 수 |
| 운영 조건 | 사내망 첫 실행, 파일 호환성, 별도 SDK 비용 중 아직 확인하지 못한 항목 |
| 결정 | 지금 사용할 기능, 조건부로 검토할 기능, 다음에 실제 자료로 확인할 한 가지 |

- [ ] Q02의 각 답변과 셀 값을 규정 원문까지 추적했다.
- [ ] Q03의 승인자와 지급 담당을 구분하고 Q05의 변경을 보류했다.
- [ ] 실행하지 않은 항목은 미실행으로 표시하고 실제 확인한 범위에 맞춰 도입 결론을 썼다.

[전체 학습계획으로 돌아가기](../../학습계획.md)
