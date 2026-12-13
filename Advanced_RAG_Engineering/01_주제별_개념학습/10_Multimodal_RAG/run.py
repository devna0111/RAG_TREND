"""10단원에서 연도와 탑승 시각에 따른 한도, 셀 주소와 전년 차이를 출력한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.tables import main

    main()
