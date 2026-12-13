# 09 · Agentic RAG 구현

**[agent.py](./agent.py)**　·　[개념](../README.md)　·　[따라쓰기](../따라쓰기.ipynb)　·　[실습 5편](../실습/README.md)　·　[단원별 코드](../../README.md#주제별-코드)

`09_Agentic_RAG` 폴더에서 [기본 예제](../run.py)를 실행하세요. Linux 서버에서는 `python3 run.py`, Windows CMD에서는 `python run.py`를 사용합니다.

## 검색을 한 번 더 한 뒤 왜 멈출까?

1. `main()`의 `responses`가 검색 도구의 응답 두 개를 미리 정합니다. `run_agent()`에서 질문, 검색 함수, 호출 한도를 확인하세요.
2. 첫 응답에는 D01이 있지만 D02가 없습니다. [근거 점검과 검색어 생성](../../07_Corrective_RAG/src/correction.py)을 거쳐 ‘분실확인서 승인자’로 다시 검색합니다.
3. D02가 들어오면 `missing`이 비고 반복을 끝냅니다. [인용 검사](../../08_Self_RAG/src/verification.py)를 거친 주장과 `decide_status()`의 상태를 함께 반환합니다.

출력의 `searches`에는 호출 두 번이, `claims`에는 D01과 D02가 남습니다. `status`는 `answered`, `stop_reason`은 `evidence_complete`입니다.

**직접 확인하기**　[장애 복구 실습](../실습/04_failure_recovery.ipynb)에서 두 번째 호출이 중복 결과를 줄 때와 예외를 일으킬 때의 종료 이유를 구분하세요.
