"""12단원에서 개발 질문으로 네 구성을 비교하고 검색과 답변의 차이를 확인한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.integrated import main

    main()
