"""단원별 안내, 기존 import와 단원 안의 실행기가 같은 원본을 찾는지 검사한다."""

from importlib import import_module
import json
from pathlib import Path
import re
from subprocess import run
import sys
from unittest import TestCase
from urllib.parse import unquote

from rag_lab import CONCEPTS, COURSE, EXPERIMENTS, PROJECTS
from rag_lab.foundations import CHAPTER, pipeline, structured_chunking
from rag_lab.practice import find_lessons
from rag_lab.weekly import WEEKS, week_folder


def reading_material():
    """과정에서 제공하는 안내서와 노트북을 찾는다. 생성한 실행 결과와 외부 저장소는 제외한다."""
    yield COURSE.parent / "README.md"
    yield COURSE / "README.md"
    yield COURSE / "학습계획.md"
    yield COURSE / "lab/README.md"
    yield COURSE / "lab/실험기록.md"
    yield PROJECTS / "실습목록.md"
    yield EXPERIMENTS / "README.md"
    yield CONCEPTS / "README.md"
    yield PROJECTS / "README.md"
    yield CHAPTER / "실습/datasets/README.md"
    for chapter in CONCEPTS.glob("[0-9][0-9]_*"):
        yield chapter / "README.md"
        yield chapter / "src/README.md"
        yield chapter / "실습/README.md"
        yield chapter / "따라쓰기.ipynb"
    yield from find_lessons().values()
    for number in WEEKS:
        folder = week_folder(number)
        yield folder / "README.md"
        yield from (folder / "notebooks").glob("[0-9][0-9]_*.ipynb")
        yield from folder.glob("따라쓰기.ipynb")


class CourseLayoutTests(TestCase):
    def test_local_links_in_guides_and_notebooks(self):
        for source in reading_material():
            content = source.read_text(encoding="utf-8")
            if source.suffix == ".ipynb":
                content = "\n".join(
                    "".join(cell["source"]) for cell in json.loads(content)["cells"]
                    if cell["cell_type"] == "markdown"
                )
            for name in re.findall(r"\]\((\.\.?/[^)#\n]+)", content):
                target = source.parent / unquote(name)
                if "[학습참고]" not in target.parts:
                    self.assertTrue(target.exists(), f"{source} → {name}")

    def test_legacy_module_names_point_to_the_chapter_source(self):
        for module in (pipeline, structured_chunking):
            expected = CHAPTER / "src" / (module.__name__.split(".")[-1] + ".py")
            self.assertTrue(Path(module.__file__).samefile(expected))
        self.assertEqual(find_lessons()["00-03-02"].parents[2], CHAPTER)

    def test_topic_modules_and_local_examples(self):
        lessons = find_lessons()
        modules = (
            "ontology", "knowledge_graph", "hybrid", "graph_search", "tuning", "routing",
            "correction", "verification", "agent", "tables", "evaluation", "integrated",
        )
        for number, name in enumerate(modules, start=1):
            with self.subTest(module=name):
                chapter = lessons[f"{number:02}-01"].parents[1]
                module = import_module(f"rag_lab.{name}")
                self.assertEqual(Path(module.__file__).resolve(), chapter / "src" / f"{name}.py")
                python = [sys.executable, "-X", "utf8", "-B", "-S"]
                local = run(
                    [*python, "run.py"], cwd=chapter, capture_output=True, encoding="utf-8", timeout=30,
                )
                package = run(
                    [*python, "-m", module.__name__], cwd=COURSE,
                    capture_output=True, encoding="utf-8", timeout=30,
                )
                self.assertEqual(local.returncode, 0, local.stderr)
                self.assertEqual(package.returncode, 0, package.stderr)
                self.assertTrue(local.stdout.strip())
                self.assertEqual(local.stdout, package.stdout)

    def test_table_layout_reads_the_chapter_data(self):
        from rag_lab import table_layout

        chapter = find_lessons()["10-02"].parents[1]
        self.assertEqual(Path(table_layout.__file__).resolve(), chapter / "src/table_layout.py")
        pages = table_layout.read_pages()
        self.assertEqual([page.page_id for page in pages], ["P1", "P2"])
        self.assertEqual(pages[1].grid[1][2], "35")

    def test_chapter_commands_run_from_inside_the_chapter(self):
        for lesson, expected in (
            ("documents", "검색할 청크 6개"),
            ("chunks", "MANUAL_v1_0000"),
            ("compare", "C 목차"),
            ("semantic", "[['A', 'B'], ['C', 'D']]"),
            ("search", "분실확인서는 소속 부서장이 승인한다."),
        ):
            with self.subTest(lesson=lesson):
                result = run(
                    [sys.executable, "-X", "utf8", "-B", "-S", "run.py", lesson],
                    cwd=CHAPTER, capture_output=True, encoding="utf-8", timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)
