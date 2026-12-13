"""08단원에서 네 가지 주장에 대해 인용 누락과 근거 불일치를 구분한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.verification import main

    main()
