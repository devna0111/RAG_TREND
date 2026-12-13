"""주차별 프로젝트를 실행하고, 직전 결과와 연결된 JSON 파일을 검증한다."""

import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

from rag_lab import COURSE, PROJECTS
from rag_lab.practice import run_lesson

WEEKS = range(1, 13)
DEFAULT_RUN = COURSE / "lab" / "runs" / "weekly"


def week_folder(week: int) -> Path:
    """번호가 일치하는 실습서 폴더 하나를 찾는다. 없는 번호나 중복 폴더는 거부한다."""
    folders = list(PROJECTS.glob(f"{week:02}주차_*"))
    if week not in WEEKS or len(folders) != 1:
        raise ValueError(f"{week:02}주차 실습서 폴더를 확인하세요.")
    return folders[0]


def load_pipeline(week: int) -> ModuleType:
    """숫자로 시작하는 실습서 폴더에서 해당 주차의 src/pipeline.py를 불러온다."""
    return import_module(f"{PROJECTS.name}.{week_folder(week).name}.src.pipeline")


def _path(week: int, run_dir: Path | None) -> Path:
    directory = run_dir if run_dir is not None else week_folder(week) / "결과예시"
    return directory / f"week{week:02}.json"


def _digest(body: dict) -> str:
    # 들여쓰기와 운영체제별 줄바꿈은 실험 결과에 영향을 주지 않는다.
    text = json.dumps(body, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))
    return sha256(text.encode("utf-8")).hexdigest()


def _read_chain(through: int, run_dir: Path | None) -> tuple[dict[int, dict], str | None]:
    """첫 주부터 검증해서 주차별 데이터와 마지막 결과의 해시를 반환한다."""
    if not 0 <= through <= len(WEEKS):
        raise ValueError("주차는 01부터 12까지입니다.")
    history = {}
    previous = None
    for week in range(1, through + 1):
        path = _path(week, run_dir)
        if not path.is_file():
            raise FileNotFoundError(f"{path} 파일이 없습니다. 먼저 --through {through:02}로 실행하세요.")
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError(f"{path}의 JSON 형식이 잘못되었습니다.") from error
        if not isinstance(record, dict) or not isinstance(record.get("data"), dict):
            raise ValueError(f"{path}의 data가 없거나 형식이 잘못되었습니다.")
        if record.get("week") != week or record.get("previous_sha256") != previous:
            raise ValueError(f"{week:02}주차가 앞선 실행 결과와 연결되지 않습니다. {path}")
        saved = record.pop("sha256", None)
        if saved != _digest(record):
            raise ValueError(f"{week:02}주차 결과가 저장 후 변경되었습니다. {path}")
        history[week] = record["data"]
        previous = saved
    return history, previous


def study(week: int, *, run_dir: Path | None = None) -> tuple[ModuleType, dict[int, dict]]:
    """노트북에 해당 주차의 모듈과 전 주까지의 입력을 준다. 경로 생략 시 예시를 읽는다."""
    module = load_pipeline(week)
    history, _ = _read_chain(week - 1, run_dir)
    return module, history


def _save_result(path: Path, record: dict) -> None:
    """결과를 새 파일로 쓴다. 동일한 결과는 재사용하고 다른 실험의 덮어쓰기는 막는다."""
    text = json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    except FileExistsError:
        if path.read_text(encoding="utf-8") != text:
            raise FileExistsError(f"{path}에 다른 결과가 있습니다. --run-dir로 새 폴더를 지정하세요.") from None


def run_week(week: int, *, run_dir: Path = DEFAULT_RUN) -> Path:
    """앞선 결과를 디스크에서 읽고 이번 주의 run(history)를 실행해 저장한 경로를 반환한다."""
    module = load_pipeline(week)
    history, previous = _read_chain(week - 1, run_dir)
    data = module.run(history)
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{week:02}주차 결과는 비어 있지 않은 dict여야 합니다.")
    record = {"week": week, "previous_sha256": previous, "data": data}
    record["sha256"] = _digest(record)
    path = _path(week, run_dir)
    _save_result(path, record)
    return path


def verify_examples() -> None:
    """새 임시 폴더에서 전 과정을 재실행해 저장 예시와 다른 첫 주차를 알려 준다."""
    _read_chain(12, None)
    with TemporaryDirectory() as folder:
        for week in WEEKS:
            path = run_week(week, run_dir=Path(folder))
            actual = json.loads(path.read_text(encoding="utf-8"))
            expected = json.loads(_path(week, None).read_text(encoding="utf-8"))
            if actual != expected:
                raise ValueError(f"{week:02}주차 실행 결과가 저장 예시와 다릅니다.")
            print(f"{week:02}주차 일치", actual["sha256"][:12])


def _run_notebook(key: str, *, show: bool) -> None:
    # 파일 경로 대신 공개된 주차와 실습 번호만 받는다.
    parts = key.split("-")
    if len(parts) != 2 or not all(len(p) == 2 and p.isdecimal() for p in parts):
        raise ValueError("노트북 번호는 01-01 형태로 지정하세요.")
    folder = week_folder(int(parts[0])) / "notebooks"
    paths = list(folder.glob(f"{parts[1]}_*.ipynb"))
    if len(paths) != 1:
        raise ValueError(f"{key}의 파일 수를 확인하세요. 사본 이름 앞에 연습_을 붙이세요.")
    run_lesson(paths[0], show_only=show)


def main() -> None:
    """단일 주차, 누적 실행, 예시 검증, 노트북 열람 중 하나를 선택한다."""
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--through", type=int, choices=WEEKS, metavar="NN", help="1주차부터 NN주차까지 실행")
    actions.add_argument("--week", type=int, choices=WEEKS, metavar="NN", help="앞선 결과를 읽어 NN주차만 실행")
    actions.add_argument("--verify", action="store_true", help="제공된 예시 12개를 재현해 검증")
    actions.add_argument("--notebook", metavar="NN-MM", help="저장 예시로 노트북 한 편 실행")
    actions.add_argument("--holdout", action="store_true", help="8주차 선택 후 처음 여는 최종 평가 전용")
    parser.add_argument("--show", action="store_true", help="--notebook의 설명과 코드만 표시")
    parser.add_argument("--run-dir", type=Path, help="실험 결과 폴더. 기본값 lab/runs/weekly")
    args = parser.parse_args()
    if args.show and not args.notebook:
        parser.error("--show는 --notebook과 함께 사용하세요.")
    if args.run_dir and not (args.week or args.through or args.holdout):
        parser.error("--run-dir는 --week, --through, --holdout에서 사용하세요.")
    run_dir = args.run_dir or DEFAULT_RUN
    try:
        if args.verify:
            verify_examples()
        elif args.notebook:
            _run_notebook(args.notebook, show=args.show)
        elif args.holdout:
            from rag_lab.evaluation import final_cases

            history, fingerprint = _read_chain(8, run_dir)
            path = run_dir / "holdout.json"
            if path.exists():
                raise FileExistsError(f"{path}에 이미 최종 평가가 있습니다. 기존 결과를 확인하세요.")
            result = load_pipeline(8).evaluate_holdout(history, final_cases())
            _save_result(path, {"week08_sha256": fingerprint, "data": result})
            print("최종 평가 저장", path)
        elif args.week or args.through:
            weeks = [args.week] if args.week else range(1, args.through + 1)
            for week in weeks:
                print(f"{week:02}주차", run_week(week, run_dir=run_dir))
        else:
            parser.print_help()
            for week in WEEKS:
                print(week_folder(week).name)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
