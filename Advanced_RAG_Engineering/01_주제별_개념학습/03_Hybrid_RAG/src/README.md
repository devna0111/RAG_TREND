# 03 · Hybrid RAG 구현

**[hybrid.py](./hybrid.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`03_Hybrid_RAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## 두 검색기가 모두 1위에 둔 문서는 무엇일까?

1. `main()`에서 ‘분실확인서 승인자’를 네 가지 방식으로 `retrieve()`에 전달합니다.
2. `bm25()`는 `tokenize()`로 나눈 단어를 세고, [벡터 검색](../../00_RAG_Foundations/src/step_04_vector_search.py)은 연속한 두 글자를 비교합니다.
3. `fuse_rankings()`는 검색기별로 각 문서에 `1 / (60 + 순위)`를 부여하고 같은 문서의 점수를 더합니다. 마지막 방식은 합쳐진 후보를 [재정렬](../../00_RAG_Foundations/src/step_05_reranking.py)합니다.

기본 질문에서는 네 방식 모두 D02를 먼저 반환합니다. BM25 결과에는 D02와 D01만 있습니다. 1위가 같아도 후보의 범위가 같은지 비교하세요.

**직접 확인하기**　[검색기와 RRF 비교](../실습/03_검색기와_RRF_비교.ipynb)에서 Q02로 질문을 바꿔 승인자 문서가 어느 단계에서 밀리는지 확인하세요.
