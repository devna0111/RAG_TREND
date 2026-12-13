# AI 서비스 기반 기술 트렌드 학습용 레포지토리

| 디렉토리 | 학습 내용 |
|---|---|
| [Advanced_RAG_Engineering](./Advanced_RAG_Engineering/) | RAG 설계부터 검색·답변 품질 평가까지 · [학습계획](./Advanced_RAG_Engineering/학습계획.md) |
| ↳ [01 주제별 개념학습](./Advanced_RAG_Engineering/01_주제별_개념학습/) | [RAG 기초](./Advanced_RAG_Engineering/01_주제별_개념학습/00_RAG_Foundations/src/)부터 온톨로지, GraphRAG, AutoRAG, Agentic RAG까지 · [00~12단원 구현 코드](./Advanced_RAG_Engineering/01_주제별_개념학습/README.md#주제별-코드) |
| ↳ [02 주차별 실습개발](./Advanced_RAG_Engineering/02_주차별_실습개발/) | 규정 검색부터 Univer 정산표 편집까지 이어지는 12주 프로젝트 · 노트북 60편 |
| ↳ [03 심화실험](./Advanced_RAG_Engineering/03_심화실험/) | 구버전과 초안이 섞인 문서에서 적용일에 맞는 규정 찾기 |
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
