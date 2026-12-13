# AI 서비스 기반 기술 트렌드 학습용 레포지토리

| 디렉토리 | 학습 내용 |
|---|---|
| [Advanced_RAG_Engineering](./Advanced_RAG_Engineering/) | RAG 설계부터 검색·답변 품질 평가까지 · [학습계획](./Advanced_RAG_Engineering/학습계획.md) |
| ↳ [주제별](./Advanced_RAG_Engineering/주제별/) | 온톨로지, 하이브리드 검색, GraphRAG, AutoRAG, Agentic RAG |
| ↳ [심화실험](./Advanced_RAG_Engineering/심화실험/) | 구버전과 초안이 섞인 문서에서 적용일에 맞는 규정 찾기 |
| ↳ [01~12주차](./Advanced_RAG_Engineering/주차별프로젝트.md) | 규정 검색부터 Univer 정산표 편집까지 이어지는 프로젝트 · 노트북 60편 |
| ↳ [`[학습참고]`](./Advanced_RAG_Engineering/%5B학습참고%5D/) | 실습에 쓰는 원본 저장소 5개의 코드와 예제 분석 |

## 참고 소스까지 함께 받기

**처음 받을 때**

```sh
git clone --recurse-submodules https://github.com/devna0111/RAG_TREND.git
cd RAG_TREND
```

**학습 전 업데이트** · `RAG_TREND/`에서 학습 자료를 받고 참고 저장소를 실습에 맞는 버전으로 동기화합니다.

```sh
git pull --ff-only
git submodule update --init --recursive
```

RAG 실습은 `cd Advanced_RAG_Engineering`으로 이동한 뒤 시작합니다.
