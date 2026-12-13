"""Linux와 Windows CMD에서 주제별 실습을 찾고, 코드를 읽거나 한 편씩 실행한다."""

import argparse
import json
from pathlib import Path
import re
import sys

from rag_lab import COURSE


def find_lessons() -> dict[str, Path]:
    """주제·폴더·파일의 두 자리 순번으로 실습 ID를 만든다. 중복 ID는 거부한다."""
    root = COURSE / "주제별"
    lessons = {}
    for folder in sorted(root.glob("[0-9][0-9]_*/실습")):
        for path in sorted(folder.rglob("[0-9][0-9]_*.ipynb")):
            parts = path.relative_to(folder).parts
            if not all(re.match(r"^[0-9]{2}_", part) for part in parts):
                continue
            lesson_id = "-".join([folder.parent.name[:2], *[part[:2] for part in parts]])
            if lesson_id in lessons:
                raise ValueError(f"실습 ID {lesson_id}가 겹칩니다. 사본의 이름 앞에 '연습_'을 붙여 주세요.")
            lessons[lesson_id] = path
    return lessons


def read_cells(path: Path) -> list[tuple[str, str]]:
    """마크다운과 Python 코드만 파일 순서대로 읽는다. 저장된 출력은 사용하지 않는다."""
    notebook = json.loads(path.read_text(encoding="utf-8"))
    return [(cell["cell_type"], "".join(cell["source"])) for cell in notebook["cells"]
            if cell["cell_type"] in ("markdown", "code")]


def run_lesson(path: Path, *, show_only: bool) -> None:
    """신뢰하는 노트북 한 편을 실행한다. --show에서는 소스만 표시한다."""
    scope = {"__name__": "__main__"}
    for number, (kind, source) in enumerate(read_cells(path), start=1):
        if kind == "markdown":
            print("\n" + source)
        elif show_only:
            print(f"\n# 셀 {number}\n{source}")
        else:
            print(f"\n[셀 {number}]")
            exec(compile(source, f"{path.name} 셀 {number}", "exec"), scope)


def main() -> None:
    """인자가 없거나 단원 번호만 있으면 목록을, 전체 ID를 받으면 해당 실습을 보여 준다."""
    # CMD에서 파일로 보낼 때 기본 코드 페이지로는 일부 수식과 필기 기호를 저장할 수 없다.
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", nargs="?", default="", help="예시 00, 00-03-01, 07-04")
    parser.add_argument("--show", action="store_true", help="실행 없이 코드와 설명만 읽기")
    args = parser.parse_args()
    lessons = find_lessons()
    if args.lesson in lessons:
        run_lesson(lessons[args.lesson], show_only=args.show)
        return
    selected = [(key, path) for key, path in lessons.items()
                if not args.lesson or key.split("-")[0] == args.lesson]
    if not selected:
        parser.error("실습 번호를 확인하세요. python -m rag_lab.practice 00 으로 목록을 볼 수 있습니다.")
    for key, path in selected:
        title = next((source.splitlines()[0].lstrip("# ") for kind, source in read_cells(path)
                      if kind == "markdown" and source), path.stem)
        print(key, re.sub(r"^\d{2}[.-]\d{1,2}\s*·\s*", "", title))


if __name__ == "__main__":
    main()
