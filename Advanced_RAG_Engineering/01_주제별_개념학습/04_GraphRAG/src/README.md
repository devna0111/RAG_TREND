# 04 · GraphRAG 구현

**[graph_search.py](./graph_search.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`04_GraphRAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## D01 한 건에서 D02를 어떻게 찾아낼까?

1. `main()`이 `expand_neighbors(["D01"])`에 첫 문서를 넘깁니다. D01의 도착점 ‘분실확인서’에서 출발하는 관계를 [관계표](../../01_Ontology/src/ontology.py)에서 찾아 D02를 추가합니다.
2. `group_procedures()`는 [경로 탐색](../../02_Knowledge_Graph/src/knowledge_graph.py)을 사용해 국내 D01·D02, 해외 D04·D05, 공통 D06으로 묶습니다.
3. `graph_search()`에서 `compare` 값에 따라 두 방식을 어떻게 선택하는지 읽어 보세요. 기본 예제는 두 결과를 따로 출력합니다.

[참고 소스](../../../../README.md#참고-소스까지-함께-받기)가 있으면 `run.py` 뒤에 `--relation 1`을 붙여 소설 예제 CSV의 첫 관계를 원문 조각까지 추적할 수 있습니다.

**직접 확인하기**　[검색 방식 비교](../실습/03_Basic_Local_Global_비교.ipynb)에서 같은 질문에 단순 검색, 이웃 확장, 지역별 묶음을 각각 적용하세요.
