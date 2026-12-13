# 12 · 통합 RAG 구현

**[integrated.py](./integrated.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`12_Integrated_RAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## 같은 첫 검색을 한 A와 C의 최종 답변이 왜 다를까?

1. `main()`은 [개발 질문](../../11_RAG_Evaluation/src/evaluation.py) 다섯 개에 A~D를 적용합니다. `run.py` 뒤에 `--detail`을 붙이면 각 실행의 검색어와 인용까지 출력합니다.
2. `run_variant()`에서 [검색 경로](../../06_Adaptive_RAG/src/routing.py)와 허용 횟수를 확인하고, [에이전트](../../09_Agentic_RAG/src/agent.py)에 전달하는 `search` 함수를 따라가세요.
3. `evaluate_case()`가 첫 검색의 `first_recall`과 최종 `status`를 따로 기록합니다.

Q02에서 A와 C의 첫 재현율은 모두 0.5입니다. A는 한 번 뒤에 `partial`로 멈춥니다. C는 두 번째 검색에서 D02를 찾아 `answered`로 끝납니다. 기본 예제는 개발용 Q 문항만 사용합니다.

**직접 확인하기**　[구성별 비교](../실습/03_variant_tradeoffs.ipynb)에서 같은 문항에서 검색 횟수와 누락된 근거를 함께 비교하세요.
