# 08 · Self-RAG 구현

**[verification.py](./verification.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`08_Self_RAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## D06을 인용해도 ‘재무팀이 승인한다’는 왜 틀릴까?

1. `main()`이 D01, D06, D03을 검색한 상황에서 주장 네 개를 `verify_fact()`에 넘깁니다.
2. 출처가 비었는지, 검색한 문서인지, [검토한 관계](../../01_Ontology/src/ontology.py)와 조건까지 일치하는지 순서대로 살펴보세요.
3. [09단원](../../09_Agentic_RAG/src/agent.py)에서 호출하는 `cite_verified()`는 검사를 통과한 주장의 값과 조건을 원문에서 다시 확인합니다.

‘재무팀’에 붙은 D06은 지급 담당의 근거입니다. 승인자 주장으로 쓰면 `unsupported`가 나옵니다. 출처를 비운 ‘48000원’은 `missing_citation`입니다.

**직접 확인하기**　[주장과 근거의 대조](../실습/01_주장과_근거의_대조.ipynb)에서 정확한 출처를 달고 검색 결과에서만 그 문서를 빼서 `not_retrieved`를 재현하세요.
