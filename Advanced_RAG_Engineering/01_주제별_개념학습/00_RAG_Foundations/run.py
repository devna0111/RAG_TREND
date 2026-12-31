"""00단원에서 원문 확인, 청크 분할, 분할 방식 비교와 검색을 실행한다."""

import argparse
from contextlib import chdir
from pathlib import Path
import sys


NOTEBOOK_LESSONS = {
    "compare": "00-03-02",
    "semantic": "00-03-03",
    "sections": "00-03-04",
}


def main() -> None:
    """이 파일 위치를 기준으로 공통 모듈을 찾고 선택한 실습 한 개만 실행한다."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "lesson", nargs="?", default="documents",
        choices=["documents", "chunks", *NOTEBOOK_LESSONS, "search"],
        help="원문 여섯 건, 겹침, 분할 방식, 문장 유사도, 부모 절, 검색과 인용 중 선택",
    )
    args = parser.parse_args()
    chapter = Path(__file__).resolve().parent
    sys.path.insert(0, str(chapter.parents[1]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.foundations import inspect_chunks, inspect_documents, pipeline
    from rag_lab.practice import find_lessons, run_lesson

    if args.lesson == "documents":
        inspect_documents.main()
    elif args.lesson == "chunks":
        inspect_chunks.main()
    elif args.lesson in NOTEBOOK_LESSONS:
        lesson_id = NOTEBOOK_LESSONS[args.lesson]
        # 노트북의 준비 셀이 같은 과정 폴더를 찾도록 실행 중에만 기준 위치를 맞춘다.
        with chdir(chapter):
            run_lesson(find_lessons()[lesson_id], show_only=False)
    else:
        print(pipeline.run_pipeline("분실확인서 승인자", k=2))


if __name__ == "__main__":
    main()
