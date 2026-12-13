# 00 실습용 데이터

- [공통 규정 표](../../../../학습계획.md#공통-실습-자료)의 D01~D06은 검색할 규정이고 Q01~Q05는 개발 질문이다. T 평가 문항은 사용하지 않는다.
- [별책](./manual.txt)은 ‘해당 서류’라는 표현을 의도적으로 넣은 가상 문서다. 청크 분할 실험에서만 사용한다.
- [정산 행](./claims.csv)의 금액은 가상 청구액이다. 규정상 한도를 뜻하지 않는다. 쉼표가 있는 숫자와 표의 행·열을 보존하는 연습에 쓴다.
- [임베딩](./vectors.jsonl)은 위 D 여섯 문장과 Q 다섯 질문을 로컬 Ollama의 `bona/bge-m3-korean:latest`로 인코딩한 1,024차원 출력이다. 모델 가중치와 정답은 들어 있지 않다. JSONL은 한 줄에 한 레코드다. 각 행의 원문 SHA-256, 차원, 모델 이름을 [읽기 코드](../../../../rag_lab/foundations/embedding_snapshot.py)로 확인한다. 소수점 6자리까지 반올림했으므로 실시간 계산과 작은 차이가 날 수 있다.

- [생성 응답](./responses.json)은 Q01~Q05의 검색 후보와 `qwen2.5:3b`의 실제 발췌 결과다. `models`에 두 모델의 해시를, 각 항목에 프롬프트의 SHA-256과 응답 원문 `raw`를 남겼다. 상위 3건을 제시하되 Q04는 5건을 넣었다. [생성 코드](../../../../rag_lab/foundations/local_models.py)의 기본값은 온도 0, 시드 17, 최대 256토큰이다. [출력 형식](../../../../rag_lab/foundations/local_rag.py)은 출처와 인용문으로 제한했다.

Q03·Q04는 답할 수 있는데도 빈 목록이 나왔다. Q05에서도 같은 모양의 응답이 나왔지만 이번에는 근거가 없어 보류가 옳다. [실습 11-03](../11_End_to_End_RAG/03_local_pipeline.ipynb)에서 후보와 인용을 함께 확인한다. 이 파일은 한 번의 실행 기록이므로 다른 환경에서 같은 출력이 보장되지는 않는다.

질문 벡터와 문서 벡터를 다른 모델로 만들면 같은 차원이라도 직접 비교할 수 없다. 모델을 바꿀 때는 둘 다 다시 만든다. 준비된 로컬 모델로 새 파일을 만들려면 과정 폴더에서 Linux는 `python3 -m rag_lab.foundations.embedding_snapshot --output mine.jsonl`, Windows CMD는 `python -m rag_lab.foundations.embedding_snapshot --output mine.jsonl`을 실행한다. `load_snapshot(Path("mine.jsonl"))`로 별도 파일을 읽는다.
