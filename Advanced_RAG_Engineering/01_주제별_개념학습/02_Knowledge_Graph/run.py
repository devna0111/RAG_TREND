"""02단원에서 서류 별칭의 유무와 출발일 변경이 근거 목록에 미치는 영향을 출력한다."""

from pathlib import Path
import sys


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    from rag_lab.knowledge_graph import main

    main()
