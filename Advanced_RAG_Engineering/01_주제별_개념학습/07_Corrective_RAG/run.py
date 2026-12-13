"""07단원에서 처음 찾은 서류를 보존하고 누락된 승인자만 다시 검색한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.correction import main

    main()
