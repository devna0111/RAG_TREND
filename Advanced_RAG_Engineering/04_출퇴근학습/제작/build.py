"""출퇴근 원고와 저장소 수업 자료를 읽어 하나의 HTML과 EPUB으로 묶는다."""

from base64 import b64decode, b64encode
from datetime import datetime, timezone
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
ROOT = BOOK.parent
TITLE = "출퇴근 RAG · 162일"
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def read(path: Path) -> str:
    """원고와 코드는 저장소에서 UTF-8로 읽는다."""
    return path.read_text(encoding="utf-8")


def course_files():
    """각 실습의 실제 경로와 단원별 보충 자료를 연결한다. 노트북은 실행하지 않는다."""
    topics = sorted((ROOT / "01_주제별_개념학습").glob("[0-9][0-9]_*"))
    weeks = sorted((ROOT / "02_주차별_실습개발").glob("[0-9][0-9]주차_*"))
    sources = {"guide": BOOK / "먼저읽기.md", "plan": ROOT / "학습계획.md",
               "versions": ROOT / "03_심화실험/README.md",
               "rules": ROOT / "03_심화실험/개정규정.jsonl",
               "taxi": topics[10] / "표자료.md", "manual": topics[0] / "실습/datasets/manual.txt",
               "data": topics[0] / "실습/datasets/README.md",
               "project": ROOT / "02_주차별_실습개발/README.md",
               "checklist": ROOT / "02_주차별_실습개발/실습목록.md",
               "record": ROOT / "lab/실험기록.md"}
    for note in sorted((ROOT / "lab/notes").glob("*.md")):
        if note.name in NOTES:
            sources["note" + str(NOTES.index(note.name))] = note
    resources = {}
    for i, folder in enumerate(topics + weeks):
        key = f"unit{i:02}" if i < len(topics) else f"week{i-len(topics)+1:02}"
        sources[key] = folder / "README.md"
        supplement = [key]
        if (folder / "따라쓰기.ipynb").exists():
            sources[key + "intro"] = folder / "따라쓰기.ipynb"
            supplement.append(key + "intro")
        for j, path in enumerate(sorted((folder / "src").glob("*.py"))):
            sources[f"{key}src{j}"] = path
            supplement.append(f"{key}src{j}")
        resources[folder] = supplement
    sources.update({f"d{i:03}": BOOK / f"하루/{i:03}.md" for i in range(1, 163)})
    return sources, resources


# 개인 메모가 자동으로 공개용 전자책에 들어가지 않도록 수업 노트만 지정한다.
NOTES = ["20261213_문서로딩_검색대상.md", "20261213_청크분할_겹침.md",
         "20261213_청크분할_세가지방식.md", "20261213_부모섹션_청크연결.md",
         "20261225_중심벡터_청크분할.md"]


def read_days(sources, resources):
    """목차의 진행 순서와 일별 원고를 읽고 중복·누락된 노트북은 오류로 알린다."""
    index = read(BOOK / "README.md")
    groups = re.findall(r"^### (\d+)–(\d+) · (.+)\n\n(.+)", index, re.M)
    days = []
    for start, end, section, route in groups:
        for n in range(int(start), int(end) + 1):
            key = f"d{n:03}"
            path = sources[key]
            raw = read(path)
            fields = raw.split("\n\n")
            if len(fields) != 12 or not fields[0].startswith(f"# {n:03} · "):
                raise ValueError(f"원고의 제목과 본문 구성을 확인하세요. {path.name}")
            _, title = fields[0].split(" · ", 1)
            part = fields[1].split(" / ")[0]
            links = re.findall(r"\]\(([^)]+)\)", raw)
            for url in links:
                if not (path.parent / url).resolve().is_file():
                    raise ValueError(f"{path.name}에서 {url}을 찾을 수 없습니다.")
            if n <= 156:
                lesson = (path.parent / next(a for a in links if a.endswith(".ipynb"))).resolve()
                sources[f"lab{n:03}"] = lesson
                folder = ROOT.joinpath(*lesson.relative_to(ROOT).parts[:2])
                extra = [f"lab{n:03}", *resources[folder]]
                if n in (5, 9, 10, 11, 12):
                    extra.insert(1, {5:"note0", 9:"note1", 10:"note2", 11:"note4", 12:"note3"}[n])
                if n in (82, 83, 84, 85, 86):
                    extra.insert(1, "taxi")
            else:
                extra = ["versions", "rules", "taxi", "lab045"]
            days.append(dict(n=n, key=key, title=title, part=part, section=section, route=route,
                             text=fields[3], example=fields[4].removeprefix("> "),
                             question=fields[6], answer=fields[8], resources=extra))
    expected = {path for folder in resources for path in folder.rglob("*.ipynb")
                if re.match(r"^(?:\d\d_|따라쓰기\.ipynb)", path.name)}
    actual = [p for p in sources.values() if p.suffix == ".ipynb"]
    if set(actual) != expected or len(actual) != len(expected) or len(actual) != 170:
        raise ValueError("원본 노트북과 수록 목록을 확인하세요.")
    if [d["n"] for d in days] != list(range(1, 163)):
        raise ValueError("목차에서 날짜가 중복되거나 빠졌습니다.")
    return days


def markdown(text: str, path: Path, paths: dict) -> str:
    """오프라인 수록 자료는 책 안에서 열고 외부 참고 링크는 원래 주소를 유지한다."""
    text = re.sub(r"</?details>|</summary>", "", text).replace("<summary>", "#### ")
    text = re.sub(r"```mermaid.*?```", "원문 → 검색용 문서 모음 → 질문에 맞는 원문 검색 → 질문과 근거를 모델에 전달 → 답변", text, flags=re.S)
    html = MD.render(text)
    # Markdown 표의 정렬 정보는 리더의 기본 스타일에 맡긴다.
    html = re.sub(' style="[^"]*"', '', html)

    def link(match):
        target, label = match.groups()
        if target.startswith(("https://", "http://")):
            return match.group()
        local = unquote(target.split("#")[0]).replace("&amp;", "&")
        target_id = paths.get((path.parent / local).resolve()) if local else None
        if target_id:
            return f'<a href="{target_id}.xhtml">{label}</a>'
        return label

    return re.sub(r'<a href="([^"]+)"[^>]*>(.*?)</a>', link, html, flags=re.S)


def notebook(path: Path, paths: dict, images: dict) -> tuple[str, str]:
    """노트북의 설명과 코드, 기존 텍스트 및 PNG 출력을 순서대로 보존한다."""
    cells = json.loads(read(path))["cells"]
    chunks = []
    for cell in cells:
        source = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            chunks.append(markdown(source, path, paths))
            continue
        chunks.append(f'<pre class="python"><code>{escape(source)}</code></pre>')
        for output in cell.get("outputs", []):
            if output["output_type"] == "stream":
                value = escape("".join(output["text"]))
                chunks.append(f'<p class="label">저장 출력</p><pre class="out">{value}</pre>')
            elif "image/png" in output.get("data", {}):
                data = output["data"]
                name = f"figure{len(images)}.png"
                images[name] = b64decode("".join(data["image/png"]))
                alt = escape("".join(data.get("text/plain", ["실습 결과"])))
                chunks.append(f'<img src="{name}" alt="{alt}" />')
            else:
                raise ValueError(f"처리하지 않은 노트북 출력이 있습니다. {path.name}")
    title = "".join(cells[0]["source"]).splitlines()[0].lstrip("# ")
    return title, "\n".join(chunks)


def materials(sources):
    """본문에서 참조할 해설, 노트북, 소스 목록을 만든다."""
    paths = {p: k for k, p in sources.items()}
    pages, images = {}, {}
    for key, path in sources.items():
        if re.fullmatch(r"d\d+", key):
            continue
        if path.suffix == ".ipynb":
            title, html = notebook(path, paths, images)
            kind = "따라쓰기" if key.endswith("intro") else "실습"
        elif path.suffix == ".md":
            text = read(path)
            title, html = text.splitlines()[0].strip("# "), markdown(text, path, paths)
            kind = "실험 기록" if key.startswith("note") else "해설"
        elif key == "rules":
            title, kind = "V01~V06 개정 규정", "자료"
            html = ""
            for line in read(path).splitlines():
                row = json.loads(line)
                meta = row["metadata"]
                end = meta["valid_until"] or "제한 없음"
                html += (f'<h2>{row["doc_id"]} · {meta["region"]} · {meta["status"]}</h2>'
                         f'<p>{escape(row["contents"])}</p><p>시작 {meta["valid_from"]} / 종료(제외) {end}</p>')
        else:
            title = path.name
            kind = "구현" if path.suffix == ".py" else "자료"
            html = f"<pre><code>{escape(read(path))}</code></pre>"
        pages[key] = dict(title=title, kind=kind, path=path.relative_to(ROOT).as_posix(), html=html)
    return pages, images


def build_html(days, pages, images):
    """이미지, 읽기 화면 및 수업을 하나의 파일에 담는다."""
    template = read(HERE / "reader.html")
    content = json.dumps({"days": days, "pages": pages}, ensure_ascii=False)
    for name, data in images.items():
        content = content.replace(name, "data:image/png;base64," + b64encode(data).decode())
    return template.replace("<!--LESSONS-->", content.replace("<", r"\u003c"))

def page(title: str, body: str) -> bytes:
    """리더가 페이지별로 글자 크기를 조절할 수 있는 XHTML 문서를 만든다."""
    document = f"""<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="ko" xml:lang="ko">
<head><title>{escape(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>{body}</body></html>"""
    ET.fromstring(document)
    return document.encode("utf-8")


def epub_documents(days, pages):
    """일별 본문을 먼저 배치하고, 오답 확인과 수업별 실습은 링크로 바로 연다."""
    docs = {}
    toc = ['<li><a href="guide.xhtml">먼저 읽기</a></li>']
    answers = []
    for day in days:
        key = day["key"]
        num = day["n"]
        name = f'{num:03} · {escape(day["title"])}'
        group = escape(day["section"])
        if num == 1 or days[num - 2]["section"] != day["section"]:
            if num > 1:
                toc.append("</ol></li>")
            toc.append(f'<li><a href="{key}.xhtml">{group}</a><ol>')
        toc.append(f'<li><a href="{key}.xhtml">{name}</a></li>')
        links = []
        for item in day["resources"]:
            info = pages[item]
            label = escape(info["title"])
            links.append(f'<li><a href="{item}.xhtml">{info["kind"]} · {label}</a></li>')
        onward = f'<a href="d{num+1:03}.xhtml">다음 날 →</a>' if num < len(days) else ""
        body = f"""
<p class="cap">{day['part']}　/　{group}　·　{num} / 162</p>
<h1>{name}</h1><p class="route">{escape(day['route'])}</p>
<h2>출근길</h2><p>{escape(day['text'])}</p><blockquote>{escape(day['example'])}</blockquote>
<h2>퇴근길</h2><p>{escape(day['question'])}</p>
<p><a href="answers.xhtml#{key}">답과 이유 보기</a>　{onward}</p>
<h3>더 읽기</h3><ul>{''.join(links)}</ul>
<p><a href="toc.xhtml">전체 목차</a> · <a href="guide.xhtml">공통 사례</a></p>"""
        answers.append(f"""<section id="{key}"><h2>{name}</h2>
<p>{escape(day['question'])}</p><blockquote>{escape(day['answer'])}</blockquote>
<p><a href="{key}.xhtml">오늘 본문으로</a>　{onward}</p></section>""")
        docs[key] = page(name, body)
    toc.append('</ol></li><li><a href="answers.xhtml">퇴근길 해설 모음</a></li>')
    docs["answers"] = page("퇴근길 해설", "".join(answers))
    refs = []
    for key, info in pages.items():
        related = [d for d in days if key in d["resources"]]
        back = "　".join(f"""<a href="{d['key']}.xhtml">{d['n']}일</a>""" for d in related)
        nav = '<p><a href="toc.xhtml">목차</a>　<a href="library.xhtml">자료실</a>　' + back + '</p>'
        header = f"""<p class="cap">{info['kind']}</p><p class="path">{escape(info['path'])}</p>"""
        body = info["html"]
        # 넓은 표는 화면을 옆으로 넘길 수 없는 리더에서도 모든 열을 볼 수 있도록 행별로 읽는다.
        if "<table>" in body:
            body = re.sub(r"<table>.*?</table>", stack_table, body, flags=re.S)
        if key == "guide":
            nav = '<p><a href="d001.xhtml">첫날로</a>　<a href="d011.xhtml">중심 벡터</a>　<a href="d013.xhtml">임베딩</a></p>'
        docs[key] = page(info["title"], nav + header + body + nav)
        full = info["path"].split("/")
        prefix = full[1] + " / " if len(full) > 2 and key.startswith(("unit", "week")) else ""
        refs.append(f'<li><a href="{key}.xhtml">{escape(prefix+info["title"])}</a></li>')
    docs["library"] = page("자료실", '<h1>자료실</h1><p>원본 경로는 저장소 기준이다. 각 수업의 코드와 저장 출력은 오프라인에서 읽을 수 있다. 외부 사이트와 원본 파일 실행에는 별도 환경이 필요하다.</p><ol>'+"".join(refs)+"</ol>")
    toc.append('<li><a href="library.xhtml">자료실 · 노트북과 구현 코드</a></li>')
    docs["toc"] = page(TITLE, f'<nav epub:type="toc"><h1>{TITLE}</h1><ol>{"".join(toc)}</ol></nav>')
    return docs


def stack_table(match) -> str:
    """폭이 넓은 표의 제목과 각 셀을 짝지어 짧은 문단으로 표시한다."""
    html = match.group()
    if html.count("<th>") < 3:
        return html
    title = re.findall(r"<th>(.*?)</th>", html, re.S)
    rows = re.findall(r"<tr>(.*?)</tr>", html, re.S)[1:]
    blocks = []
    for row in rows:
        cells = re.findall(r"<td>(.*?)</td>", row, re.S)
        blocks.append("<p>" + "<br/>".join(
            f"<strong>{col}</strong>　{cell}" for col, cell in zip(title, cells, strict=True)
        ) + "</p>")
    return "<hr/>".join(blocks)


def build_epub(days, pages, images):
    """본문과 부록, 목차, 그림을 EPUB 3 형식으로 묶고 누락된 내부 링크를 확인한다."""
    docs = epub_documents(days, pages)
    for key, data in docs.items():
        for href in re.findall(r'href="([^"]+)\.xhtml(?:#[^"]+)?"', data.decode()):
            if href not in docs:
                raise ValueError(f"{key}에서 {href}를 찾을 수 없습니다.")
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as book:
        book.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)
        book.writestr("META-INF/container.xml", """<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="book/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>""")
        book.writestr("book/style.css", read(HERE / "epub.css"))
        manifest = ['<item id="style" href="style.css" media-type="text/css"/>']
        for name, data in images.items():
            book.writestr(f"book/{name}", data)
            manifest.append(f'<item id="{name}" href="{name}" media-type="image/png"/>')
        spine = []
        main = ["guide", *[d["key"] for d in days], "toc", "answers", "library"]
        for key in main + [k for k in docs if k not in main]:
            book.writestr(f"book/{key}.xhtml", docs[key])
            prop = ' properties="nav"' if key == "toc" else ""
            manifest.append(f'<item id="{key}" href="{key}.xhtml" media-type="application/xhtml+xml"{prop}/>')
            spine.append(f'<itemref idref="{key}"/>')
        modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        book.writestr("book/content.opf", f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="uid" version="3.0">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">urn:uuid:8ddf57da-d770-40fa-acf2-715d0100c6be</dc:identifier>
<dc:title>{TITLE}</dc:title><dc:language>ko</dc:language>
<dc:creator>Advanced RAG Engineering</dc:creator><meta property="dcterms:modified">{modified}</meta>
</metadata><manifest>{''.join(manifest)}</manifest><spine>{''.join(spine)}</spine></package>""")
    return buffer.getvalue()


def main():
    """두 판을 모두 구성한 뒤 기존 RAG-162.html과 RAG-162.epub을 갱신한다."""
    sources, resources = course_files()
    days = read_days(sources, resources)
    pages, images = materials(sources)
    epub = build_epub(days, pages, images)
    html = build_html(days, pages, images)
    (BOOK / "RAG-162.epub").write_bytes(epub)
    (BOOK / "RAG-162.html").write_text(html, encoding="utf-8")
    print(f"본문 {len(days)}편, 수록 자료 {len(pages)}편, 그림 {len(images)}장")


if __name__ == "__main__":
    main()
