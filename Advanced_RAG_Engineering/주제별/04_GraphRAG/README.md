# 04 · GraphRAG

← [Hybrid RAG](../03_Hybrid_RAG/README.md)　·　[학습계획](../../학습계획.md)　·　[공통 자료](../../학습계획.md#공통-실습-자료)　·　[실험 기록지](../../실험기록.md)　·　[AutoRAG](../05_AutoRAG/README.md) →

> **그래프를 거치면 어떤 질문에서 근거가 더 잘 모일까?**

**목표** · 한 개체 주변의 사실을 묻는 질문과 자료 전체를 종합하는 질문을 분리한다. [GraphRAG 원 논문](https://arxiv.org/abs/2404.16130)의 문제의식인 전체 자료 종합을 먼저 읽고, 현재 Microsoft 구현의 여러 검색 방법을 비교한다.

## 원리와 준비

1. [실습서 04](../../04주차_GraphRAG_인덱싱/README.md)의 PowerShell 예제로 관계 한 건에서 원문 청크까지 추적한다. 이 예제의 소설 데이터와 출장비 실험의 데이터는 분리한다.
2. 모델이 있으면 D01~D06으로 별도 색인을 만든다. [추출 단계](../../[학습참고]/graphrag/packages/graphrag/graphrag/index/workflows/extract_graph.py)의 `run_workflow`에서 관계와 개체를 확인한다. 02의 사람이 작성한 관계표는 비교 정답으로만 쓴다.
3. [실습서 06](../../06주차_업무_온톨로지_적용/README.md)처럼 개체 유형만 변경한 색인을 별도로 만든다. 원문과 모델은 유지한다. 인덱싱이 실패하면 해당 조건을 실패로 남긴다.

## 비교 실험

| 질문 | 우선 비교 | 예상과 달라질 수 있는 점 |
|---|---|---|
| Q01 국내 기한 | 일반 검색과 Basic | 한 문서로 끝나는 사실에 추가 비용이 드는가? |
| Q02 국내 승인자 | Basic과 Local | 서류가 추출되지 않으면 Local에서도 D02가 빠질 수 있다. |
| Q03 승인과 지급 | Local과 DRIFT | 추가 질문이 재무팀의 역할을 바로잡았는가? |
| Q04 국내외 절차 | 일반 검색과 Global | 요약에서 지역별 서류나 승인 조건이 사라지지 않았는가? |

**코드에서 확인** · [LocalSearchMixedContext.build_context](../../[학습참고]/graphrag/packages/graphrag/graphrag/query/structured_search/local_search/mixed_context.py)에서 개체와 원문이 어떤 순서로 문맥에 들어가는지 표시한다. [GlobalSearch](../../[학습참고]/graphrag/packages/graphrag/graphrag/query/structured_search/global_search/search.py)에서는 보고서별 응답을 어떤 방식으로 종합하는지 확인한다.

**모델 없이** · Q04의 모의 요약을 “두 지역 모두 확인서를 제출하고 재무팀이 지급한다”로 놓는다. 승인자 두 명과 서류 차이, 승인 완료 조건을 원문에서 되살린다. 이 결과는 요약 검토 연습으로만 기록한다.

**완료 기준** · 원문까지 추적한 관계, 필수 사실 누락, 색인 생성 비용, 질의별 호출을 비교한다. 보고서 ID를 원문 ID처럼 채점하지 않는다. 전체 종합의 이점을 판단하려면 주제가 여러 개인 자료로 확장한다.

**연결 실습**　[실습서 04 · GraphRAG 인덱싱](../../04주차_GraphRAG_인덱싱/README.md)　·　[실습서 05 · GraphRAG 검색 전략](../../05주차_GraphRAG_검색_전략/README.md)　·　[실습서 06 · 업무 온톨로지 적용](../../06주차_업무_온톨로지_적용/README.md)
