"""03단원에서 한 질문에 네 가지 검색 방식을 적용하고 원문 ID 순위를 출력한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.hybrid import main

    main()
