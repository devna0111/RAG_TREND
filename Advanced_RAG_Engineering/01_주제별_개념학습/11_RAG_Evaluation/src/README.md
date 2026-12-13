# 11 · RAG 평가 구현

**[evaluation.py](./evaluation.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`11_RAG_Evaluation` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## 검색 결과를 한 건 더 받으면 두 지표가 어떻게 바뀔까?

1. `main()`은 검색 순위를 D01, D04, D02로 고정합니다. 필요한 근거는 D01과 D02입니다.
2. `precision_at_k()`는 관련 있는 원문 수를 K로 나눕니다. `recall_at_k()`는 찾은 근거 묶음의 수를 필요한 묶음 수로 나눕니다.
3. 근거가 없는 질문은 `abstention_score()`에서 따로 봅니다. 정상 보류와 검색 오류를 구별하세요.

K가 2일 때 두 지표 모두 0.50입니다. D02까지 포함하면 정밀도는 0.67, 재현율은 1.00입니다. [12단원](../../12_Integrated_RAG/src/integrated.py)에서는 이 재현율을 첫 검색 결과에 적용합니다.

**직접 확인하기**　[근거 묶음 실습](../실습/01_grouped_recall.ipynb)에서 같은 근거를 대신할 수 있는 문서가 둘일 때 몇 번 적중으로 세는지 확인하세요.
