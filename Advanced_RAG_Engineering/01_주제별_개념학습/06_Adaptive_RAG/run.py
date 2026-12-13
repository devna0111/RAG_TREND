"""06단원에서 개발 질문별로 첫 검색 경로와 답변에 필요한 관계를 출력한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.routing import main

    main()
