# RAG TREND

한국어 업무 문서로 검색과 답변을 검증하는 학습 저장소입니다.

## [Advanced RAG Engineering](./Advanced_RAG_Engineering/README.md)

**[학습계획과 10분 진단](./Advanced_RAG_Engineering/학습계획.md)**　·　[처음 시작하기](./Advanced_RAG_Engineering/주제별/00_RAG_Foundations/README.md)　·　[심화 실험 · 하루 차이로 승인자가 바뀐다](./Advanced_RAG_Engineering/심화실험/README.md)

출장비 규정에서 서류와 승인자를 찾아내는 문제로 시작합니다. 온톨로지, GraphRAG, AutoRAG, Agentic RAG를 같은 질문으로 비교하고 답변의 근거를 검증합니다.

## 참고 소스까지 함께 받기

```sh
git clone --recurse-submodules https://github.com/devna0111/RAG_TREND.git
cd RAG_TREND/Advanced_RAG_Engineering
```

이미 복제한 자료를 갱신할 때는 저장소 최상위인 `RAG_TREND/`에서 다음 명령을 실행합니다. Git이 [서브모듈 설정](./.gitmodules)에 지정된 다섯 저장소를 `Advanced_RAG_Engineering/[학습참고]/`에 준비합니다.

```sh
git pull --ff-only
git submodule update --init --recursive
cd Advanced_RAG_Engineering
```

학습 문서와 예제는 일반 복제만으로도 읽을 수 있습니다. 참고 저장소 안의 코드로 이어지는 링크는 서브모듈을 받은 뒤 로컬 편집기에서 엽니다.
