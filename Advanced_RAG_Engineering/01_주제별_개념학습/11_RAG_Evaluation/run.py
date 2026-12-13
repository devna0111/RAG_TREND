"""11단원에서 검색 개수에 따른 정밀도와 재현율을 비교하고 보류와 장애를 따로 채점한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.evaluation import main

    main()
