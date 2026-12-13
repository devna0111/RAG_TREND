# 05 · AutoRAG 구현

**[tuning.py](./tuning.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`05_AutoRAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## 평균 재현율이 같은 세 후보 중 왜 vector가 선택될까?

1. `compare_methods()`는 [검색기](../../03_Hybrid_RAG/src/hybrid.py)만 바꾸고 [평가 함수](../../11_RAG_Evaluation/src/evaluation.py)로 개발 문항별 Recall@K를 구합니다. 정답 근거가 없는 Q05는 평균에서 빠집니다.
2. `choose_method()` 안의 `priority()`에서 평균 재현율, 검색 채널 수, 재정렬 여부, 이름을 비교하는 순서를 읽으세요.

`vector`, `rrf`, `rerank`의 출력 평균은 모두 0.692입니다. `CHANNELS`에서 `vector`만 검색 채널을 한 개 사용합니다. 이 선택이 [다음 단원의 기본값](../../06_Adaptive_RAG/src/routing.py)에 자동으로 저장되지는 않습니다.

[참고 소스](../../../../README.md#참고-소스까지-함께-받기)를 받았다면 `run.py` 뒤에 `--legacy`를 붙여 AutoRAG Legacy에 저장된 별도 실험의 후보와 채택 결과를 읽어 보세요.

**직접 확인하기**　[검색 깊이와 평가 지표](../실습/03_검색_깊이와_평가_지표.ipynb)에서 상위 몇 건까지 평가하느냐에 따라 선택이 달라지는지 비교하세요.
