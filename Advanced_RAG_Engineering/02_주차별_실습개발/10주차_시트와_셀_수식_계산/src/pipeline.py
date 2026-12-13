"""10주차 · 셀의 위치를 확인하고 정산표 사본에서 두 청구액의 합계를 검산한다."""

import re
from copy import deepcopy

from rag_lab.workbook import find_row


def cell_keys(sheet: dict, address: str) -> tuple[str, str]:
    """단일 A1 주소를 cellData의 (행 키, 열 키)로 바꾼다. 양식과 경계를 검사한다."""
    match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", address)
    if not match:
        raise ValueError("대문자 열과 1부터 시작하는 행 번호를 사용하세요.")
    column = 0
    for letter in match[1]:
        column = column * 26 + ord(letter) - ord("A") + 1
    row = int(match[2])
    if row > sheet["rowCount"] or column > sheet["columnCount"]:
        raise ValueError(f"{address}가 시트 범위를 벗어났습니다.")
    return str(row - 1), str(column - 1)


def read_cell(sheet: dict, address: str) -> dict:
    """셀의 값·수식 등 원래 속성을 복사한다. 아직 없는 셀은 빈 사전으로 반환한다."""
    row, column = cell_keys(sheet, address)
    return deepcopy(sheet["cellData"].get(row, {}).get(column, {}))


def inspect_target(workbook: dict, claim_id: str, columns: str) -> dict:
    """정산 건을 다시 찾아 연속된 열의 주소와 1행짜리 값 배열, 기존 셀을 반환한다.

    D열도 조회할 수 있다. 편집 권한은 다음 주차에서 별도로 확인한다.
    """
    if not columns or columns not in "ABCDEFG":
        raise ValueError("정산표 A~G에서 연속된 열을 지정하세요.")
    number = find_row(workbook, claim_id)
    sheet = workbook["sheets"]["claims"]
    addresses = [f"{letter}{number}" for letter in columns]
    cells = {address: read_cell(sheet, address) for address in addresses}
    row = sheet["cellData"][str(number - 1)]
    cell_range = addresses[0] if len(columns) == 1 else f"{addresses[0]}:{addresses[-1]}"
    return {
        "range": cell_range,
        "before": [[cell.get("v") for cell in cells.values()]],
        "occupied": [address for address in addresses if cell_keys(sheet, address)[1] in row],
    }


def check_total(workbook: dict) -> dict:
    """D4의 수식 원문을 검사하고 D2와 D3의 정수 금액을 직접 더한다.

    저장된 계산값이 있으면 기대값과 비교한다. 입력 오류, 수식 손실, 오래된 값은
    ValueError로 알린다. 임의 수식을 평가하거나 Univer 엔진을 실행하지 않는다.
    """
    sheet = workbook["sheets"]["claims"]
    total = read_cell(sheet, "D4")
    if total.get("f") != "=SUM(D2:D3)":
        raise ValueError("D4에 두 청구액을 합산하는 원래 수식이 필요합니다.")
    amounts = {}
    for address in ("D2", "D3"):
        cell = read_cell(sheet, address)
        if "f" in cell or type(cell.get("v")) is not int:
            raise ValueError(f"{address}는 원 단위 정수로 입력해야 합니다.")
        amounts[address] = cell["v"]
    expected = sum(amounts.values())
    cached = total.get("v")
    if cached is not None and (type(cached) is not int or cached != expected):
        raise ValueError("D4에 저장된 계산값과 두 청구액의 합계가 다릅니다.")
    return {
        "amounts": amounts,
        "formula": total["f"],
        "expected_won": expected,
        "cached_won": cached,
    }


def rehearse_amount_change(workbook: dict, claim_id: str, *, delta_won: int) -> dict:
    """사본의 한 청구액만 증감하고 전체를 원복한다. 원 단위 검산 기록과 사본을 반환한다."""
    trial = deepcopy(workbook)
    sheet = trial["sheets"]["claims"]
    address = f"D{find_row(trial, claim_id)}"
    if address not in ("D2", "D3") or type(delta_won) is not int:
        raise ValueError("합산 범위에 있는 건과 원 단위 정수 증감액을 지정하세요.")

    initial = check_total(trial)
    row, column = cell_keys(sheet, address)
    amount_cell = sheet["cellData"][row][column]
    amount_cell["v"] += delta_won
    # Python으로 엔진의 계산 결과를 만들어 넣지 않는다. 수정 전 캐시는 잠시 제외한다.
    total_cell = sheet["cellData"]["3"]["3"]
    original_total = deepcopy(total_cell)
    total_cell.pop("v", None)
    changed = check_total(trial)

    amount_cell["v"] = initial["amounts"][address]
    total_cell.update(original_total)
    restored = check_total(trial)
    if trial != workbook or changed["expected_won"] - initial["expected_won"] != delta_won:
        raise ValueError("청구액 증감 또는 정산표 복원을 확인하세요.")
    return {
        "workbook": trial,
        "formula_trials": [
            {"phase": "initial", **initial},
            {"phase": "changed", **changed},
            {"phase": "restored", **restored},
        ],
    }


def run(history: dict[int, dict]) -> dict:
    """9주차 정산표를 검산·복원하고 세 요청의 현재 범위를 다음 주차에 전달한다."""
    source = history[9]
    domestic_id = source["requests"]["Q02"]["claim"]["claim_id"]
    result = rehearse_amount_change(source["workbook"], domestic_id, delta_won=2000)
    targets = {}
    for question_id, request in source["requests"].items():
        targets[question_id] = inspect_target(
            result["workbook"], request["claim"]["claim_id"], request["columns"]
        )
    return {**result, "targets": targets}
