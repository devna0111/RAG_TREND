"""09단원에서 미리 정한 검색 응답 두 번으로 인용과 종료 이유를 확인한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.agent import main

    main()
