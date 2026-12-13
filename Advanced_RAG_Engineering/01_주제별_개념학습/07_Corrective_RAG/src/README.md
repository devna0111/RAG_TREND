# 07 · Corrective RAG 구현

**[correction.py](./correction.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`07_Corrective_RAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## 이미 찾은 서류를 활용해 승인자만 다시 찾으려면?

1. `main()`의 첫 검색 결과는 D01, D06, D04로 고정돼 있습니다. `inspect_evidence()`가 [필요한 관계](../../06_Adaptive_RAG/src/routing.py)와 검색된 문서의 주석을 대조합니다.
2. D01에서 찾은 ‘분실확인서’를 출발점으로 삼아 `repair_query()`가 ‘분실확인서 승인자’를 만듭니다.
3. [검색기](../../03_Hybrid_RAG/src/hybrid.py)가 반환한 문서를 기존 결과에 더하고 `inspect_evidence()`를 다시 호출합니다.

첫 결과의 서류가 최종 근거에도 남았는지 확인하세요. D02에서 소속 부서장을 찾으면 빈칸 목록이 `[]`가 됩니다.

**직접 확인하기**　[기존 근거를 이어서 복구](../실습/05_기존_근거를_이어서_복구.ipynb)에서 추가 검색이 실패할 때 어떤 근거까지 답변에 남길 수 있는지 확인하세요.
