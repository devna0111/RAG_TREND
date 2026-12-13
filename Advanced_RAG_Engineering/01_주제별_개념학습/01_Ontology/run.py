"""01단원에서 승인자 후보 세 가지의 유형 검사 결과와 원문 주석의 일치 여부를 비교한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.ontology import main

    main()
