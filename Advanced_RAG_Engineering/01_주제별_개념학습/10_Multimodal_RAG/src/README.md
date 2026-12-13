# 10 · Multimodal RAG 구현

**[tables.py](./tables.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`10_Multimodal_RAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## 국내 택시비 35,000원을 원본 셀까지 추적할 수 있을까?

1. [tables.py](./tables.py)의 `main()`에서 2026년 국내 출장, 현지 탑승 시각 22시를 `lookup_limit()`에 넘깁니다.
2. `is_night()`가 야간 열을 고릅니다. [표자료.md](../표자료.md)의 P2에서 국내 행과 야간 열이 만나는 C2의 값은 35입니다. `Limit.won`이 천 원 단위를 원으로 바꿉니다.
3. [table_layout.py](./table_layout.py)는 실습 노트북에서 사용합니다. `read_pages()`와 `cell_boxes()`는 표와 셀 좌표를, `draw_digits()`와 `bit_distance()`는 숫자 이미지와 픽셀 차이를 다룹니다.

출력 첫 줄에서 `P2 C2 35,000원`을 확인하세요. 표의 기준이 1회당 금액이라 하루 누적 한도에는 `None`을 반환합니다.

**직접 확인하기**　[PDF 위치 실습](../실습/02_page_regions.ipynb)에서 C2에 대응하는 좌표를 확인하고 숫자가 이웃 셀에 포함되는 경계를 찾아보세요.
