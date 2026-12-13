# RAG TREND

한국어 출장비 규정을 예제로 RAG 검색을 평가하고, 근거가 확인된 답변을 정산표에 반영하는 **12주 24회 실습**입니다.

**[전체 학습계획과 실습 자료](./학습계획.md)** · [1주차 시작하기](./01주차_온톨로지와_지식그래프/README.md) · [9주차 정산표 실습](./09주차_Univer_아키텍처와_문서_모델/README.md)

| 과정 | 실습 내용 | 참고 저장소 |
|---|---|---|
| 1~3주차 | 규정의 관계를 정리하고 검색 품질을 채점합니다. | [MindMap](https://github.com/bryanshim/AItutor21-MindMap), [AutoRAG](https://github.com/Marker-Inc-Korea/AutoRAG) |
| 4~8주차 | 그래프 검색과 추가 검색을 비교하고 인용 근거를 확인합니다. | [GraphRAG](https://github.com/microsoft/graphrag), [AutoRAG](https://github.com/Marker-Inc-Korea/AutoRAG) |
| 9~12주차 | 정산표의 수식을 검산하고 승인된 셀 변경을 검증합니다. | [Univer](https://github.com/dream-num/univer), [Univer Workspace](https://github.com/dream-num/univer-workspace) |

## 처음 내려받기

참고 저장소 5개는 학습계획을 작성할 때 확인한 커밋에 고정된 Git 서브모듈입니다. 다음 명령으로 실습 자료와 참고 소스를 함께 받습니다.

```sh
git clone --recurse-submodules https://github.com/devna0111/RAG_TREND.git
cd RAG_TREND
```

이미 복제했는데 참고 폴더가 비어 있다면 저장소 최상위 폴더에서 다음 명령을 실행합니다. 주차별 자료의 소스 링크는 서브모듈을 받은 뒤 로컬 편집기에서 열 수 있습니다.

```sh
git submodule update --init --recursive
```

## 학습 자료 업데이트

```sh
git pull --ff-only
git submodule update --init --recursive
```

실습 명령은 `학습계획.md`가 있는 폴더에서 실행합니다. 직접 작성한 실습 코드는 `lab/`, 학습 기록은 `lab/notes/`에 두면 참고 저장소와 분리해 관리할 수 있습니다.
