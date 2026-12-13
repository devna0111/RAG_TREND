/** 10~12주차 실습 결과를 읽어 Univer의 새 메모리 사본에서 승인·계산·다시 열기를 확인한다. */
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { createSpreadsheetEngine, FUniver, verifyTotal } from '../10주차_시트와_셀_수식_계산/check_formula.mjs'

async function readResult(directory, week) {
  const result = JSON.parse(await readFile(join(directory, 'week' + week + '.json'), 'utf8'))
  assert.equal(result.week, week)
  return result
}

async function withCopy(input, experiment) {
  const univer = createSpreadsheetEngine()
  try {
    const api = FUniver.newAPI(univer)
    const book = api.createWorkbook(structuredClone(input))
    const sheet = book.getSheetBySheetId('claims')
    assert.ok(sheet, '정산 시트가 없습니다.')
    return await experiment(api, book, sheet)
  } finally {
    univer.dispose()
  }
}

function cells(workbook, columns) {
  const rows = workbook.sheets.claims.cellData
  return ['1', '2'].map((row) => columns.map((col) => rows[row][col]?.v ?? null))
}

/** 기존 금액을 바꿔 수식을 확인하고 원복한 뒤, 승인된 두 행의 E~G만 기록한다. */
async function replay(directory) {
  const ten = await readResult(directory, 10)
  const eleven = await readResult(directory, 11)
  const twelve = await readResult(directory, 12)
  assert.equal(eleven.previous_sha256, ten.sha256)
  assert.equal(twelve.previous_sha256, eleven.sha256)
  const { workbook, formula_trials: trials } = ten.data
  assert.deepEqual(workbook, eleven.data.workbook)
  const protectedCells = cells(workbook, ['0', '1', '2', '3'])
  const expected = cells(twelve.data.workbook, ['4', '5', '6'])
  assert.deepEqual([...twelve.data.changed_cells].sort(), ['E2', 'E3', 'F2', 'F3', 'G2', 'G3'])
  assert.deepEqual(cells(twelve.data.workbook, ['0', '1', '2', '3']), protectedCells)

  const saved = await withCopy(workbook, async (api, book, sheet) => {
    assert.deepEqual(sheet.getRange('A2:D3').getValues(), protectedCells)
    for (const trial of trials) {
      if (trial.phase !== 'initial') sheet.getRange('D2').setValue(trial.amounts.D2)
      await verifyTotal(api, sheet, trial.expected_won)
    }
    assert.deepEqual(sheet.getRange('A2:D3').getValues(), protectedCells)
    for (const [index, key] of ['Q02', 'Q03'].entries()) {
      const proposal = eleven.data.proposals[key]
      const row = index + 2
      assert.equal(proposal.range, 'E' + row + ':G' + row)
      assert.equal(sheet.getRange('A' + row).getValue(), proposal.claim.claim_id)
      assert.deepEqual(proposal.after, [expected[index]])
      const target = sheet.getRange(proposal.range)
      assert.deepEqual(target.getValues(), proposal.before)
      target.setValues(proposal.after)
    }
    assert.deepEqual(sheet.getRange('E2:G3').getValues(), expected)
    return JSON.parse(JSON.stringify(book.save()))
  })

  await withCopy(saved, async (api, book, sheet) => {
    await verifyTotal(api, sheet, twelve.data.total.expected_won)
    assert.deepEqual(sheet.getRange('A2:D3').getValues(), protectedCells)
    assert.deepEqual(sheet.getRange('E2:G3').getValues(), expected)
    assert.equal(book.save().sheets.claims.cellData[3][3].f, '=SUM(D2:D3)')
    console.log('Univer 재열기 통과', sheet.getRange('E2:G3').getValues())
  })
}

await replay(process.argv[2] ?? 'lab/runs/weekly')
