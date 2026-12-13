import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'

import { LocaleType, Univer } from '@univerjs/core'
import { FUniver } from '@univerjs/core/facade'
import { UniverDocsPlugin } from '@univerjs/docs'
import { UniverFormulaEnginePlugin } from '@univerjs/engine-formula'
import { UniverRenderEnginePlugin } from '@univerjs/engine-render'
import { UniverSheetsPlugin } from '@univerjs/sheets'
import { UniverSheetsFormulaPlugin } from '@univerjs/sheets-formula'
import { UniverSheetsNumfmtPlugin } from '@univerjs/sheets-numfmt'
import sheetsEnUS from '@univerjs/sheets/locale/en-US'
import '@univerjs/engine-formula/facade'
import '@univerjs/sheets/facade'
import '@univerjs/sheets-formula/facade'
import '@univerjs/sheets-numfmt/facade'

/** 브라우저 없이 시트와 수식을 다룰 수 있도록 공개 플러그인을 등록한다. */
export function createSpreadsheetEngine() {
  const univer = new Univer({
    locale: LocaleType.EN_US,
    locales: { [LocaleType.EN_US]: sheetsEnUS },
  })
  univer.registerPlugin(UniverRenderEnginePlugin)
  univer.registerPlugin(UniverFormulaEnginePlugin)
  univer.registerPlugin(UniverDocsPlugin)
  univer.registerPlugin(UniverSheetsPlugin)
  univer.registerPlugin(UniverSheetsFormulaPlugin)
  univer.registerPlugin(UniverSheetsNumfmtPlugin)
  return univer
}

/** 계산 반영을 기다린 뒤 수식 원문과 계산값을 모두 확인한다. 불일치하거나 시간이 초과되면 중단한다. */
export async function verifyTotal(univerAPI, sheet, expectedTotal) {
  await univerAPI.getFormula().onCalculationResultApplied(10000)
  const total = sheet.getRange('D4')
  const formula = total.getFormula()
  const value = total.getValue()
  assert.equal(formula, '=SUM(D2:D3)')
  assert.equal(value, expectedTotal)
  console.log('D2', sheet.getRange('D2').getValue(), 'D4', formula, '→', value)
}

/** 같은 폴더에 있는 정산표를 읽고 금액을 바꿨다가 복원한다. 파일에는 쓰지 않는다. */
async function checkClaimFormula() {
  const input = JSON.parse(await readFile(new URL('./출장정산.json', import.meta.url), 'utf8'))
  const univer = createSpreadsheetEngine()
  try {
    const univerAPI = FUniver.newAPI(univer)
    const workbook = univerAPI.createWorkbook(input)
    const sheet = workbook.getSheetBySheetId('claims')
    assert.ok(sheet, '정산 시트를 찾지 못했습니다.')
    assert.deepEqual(sheet.getRange('A2:D3').getValues(), [
      ['C-01', '국내', '분실', 48000],
      ['C-02', '해외', '분실', 72000],
    ])

    const amount = sheet.getRange('D2')
    const original = amount.getValue()
    await verifyTotal(univerAPI, sheet, 120000)
    amount.setValue(50000)
    await verifyTotal(univerAPI, sheet, 122000)
    amount.setValue(original)
    await verifyTotal(univerAPI, sheet, 120000)

    const saved = workbook.save().sheets.claims.cellData
    assert.equal(saved[1][3].v, original)
    assert.equal(saved[3][3].f, '=SUM(D2:D3)')
  } finally {
    univer.dispose()
  }
}

export { FUniver }

// 12주차에서 엔진을 가져올 때 10주차 실험까지 자동 실행하지 않는다.
if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  await checkClaimFormula()
}
