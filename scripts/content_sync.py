"""03-content 원고와 06-site 본문을 맞춥니다.

    python scripts/content_sync.py export   # 현재 사이트 본문을 원고(md)로 저장
    python scripts/content_sync.py build    # 원고를 사이트에 반영 (이어서 polish_site.py 실행됨)
    python scripts/content_sync.py check    # 원고로 다시 만든 결과가 현재 사이트와 같은지 확인

머리글·메뉴·갤러리는 polish_site.py 가 만들고, 원고는 제목·요약문·확인일·본문을 담습니다.
마크다운으로 똑같이 되돌릴 수 없는 블록(일정 타임라인, 계산기 등)은 HTML 그대로 둡니다.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

PROJECT = Path(__file__).resolve().parent.parent
CONTENT = PROJECT / "03-content"
SITE_DIR = PROJECT / "06-site"
EXT = ["tables", "attr_list"]


def read(path):
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def split_front(text):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def meta_of(front):
    return {k: v.strip().strip('"') for k, v in re.findall(r"^(\w+):[ \t]*(.*)$", front, re.M)}


def page_url(meta):
    if meta.get("url"):
        return meta["url"]
    menu, slug = meta.get("menu"), meta.get("slug")
    if not menu or not slug:
        return None
    return f"/{menu}/" if slug == menu else f"/{menu}/{slug}/"


def sources():
    """url -> 원고 파일"""
    out = {}
    for path in sorted(CONTENT.rglob("*.md")):
        front, _ = split_front(read(path))
        url = page_url(meta_of(front))
        if url:
            out[url] = path
    return out


def pages(site):
    for path in sorted(site.rglob("index.html")):
        rel = path.parent.relative_to(site).as_posix()
        if rel != ".":
            yield f"/{rel}/", path


def is_gallery(node):
    if not isinstance(node, Tag):
        return False
    if node.name == "script" and str(node.get("src", "")).endswith("gallery.js"):
        return True
    return node.name == "section" and "gallery" in node.get("class", [])


def body_nodes(article):
    """머리글(경로, 제목, 대표 사진)과 갤러리를 뺀 본문 블록."""
    nodes = []
    for node in article.children:
        if isinstance(node, Comment):
            continue
        if isinstance(node, NavigableString):
            if node.strip():
                nodes.append(node)
            continue
        classes = node.get("class", [])
        if node.name == "ol" and "crumbs" in classes:
            continue
        if node.name == "header" and "post-head" in classes:
            continue
        if node.name == "figure" and "hero" in classes:
            continue
        if is_gallery(node):
            continue
        nodes.append(node)
    return nodes


def canon(markup):
    soup = BeautifulSoup(markup, "html.parser")
    for s in list(soup.find_all(string=True)):
        t = re.sub(r"\s+", " ", str(s))
        if not t.strip():
            s.extract()
        else:
            s.replace_with(t.strip())
    for tag in soup.find_all(True):
        tag.attrs = dict(sorted(tag.attrs.items()))
    return str(soup)


def render(md_text):
    soup = BeautifulSoup(markdown.markdown(md_text, extensions=EXT), "html.parser")
    for table in soup.find_all("table", recursive=False):
        table.wrap(soup.new_tag("div", attrs={"class": "tbl"}))
    return str(soup)


def inline(node):
    parts = []
    for child in node.children:
        if isinstance(child, NavigableString):
            parts.append(re.sub(r"\s*\n\s*", " ", str(child)))
        elif child.name == "a" and set(child.attrs) == {"href"}:
            parts.append(f"[{inline(child)}]({child['href']})")
        elif child.name == "strong" and not child.attrs:
            parts.append(f"**{inline(child)}**")
        elif child.name == "em" and not child.attrs:
            parts.append(f"*{inline(child)}*")
        else:
            parts.append(str(child))
    return "".join(parts).strip()


def to_markdown(node):
    name = node.name
    if name in ("h2", "h3", "h4") and set(node.attrs) <= {"id"}:
        anchor = f" {{#{node['id']}}}" if node.get("id") else ""
        return "#" * int(name[1]) + " " + inline(node) + anchor
    if name == "p" and not node.attrs:
        return inline(node)
    if name in ("ul", "ol") and not node.attrs:
        items = node.find_all("li", recursive=False)
        return "\n".join(f"{'-' if name == 'ul' else str(i) + '.'} {inline(li)}" for i, li in enumerate(items, 1))
    if name == "blockquote" and not node.attrs:
        return "> " + inline(node.p or node)
    if name == "div" and node.get("class") == ["tbl"] and node.table:
        rows = [[inline(c).replace("|", "\\|") for c in tr.find_all(["th", "td"], recursive=False)]
                for tr in node.table.find_all("tr")]
        if not rows or len({len(r) for r in rows}) != 1:
            return None
        lines = ["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * len(rows[0])]
        lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
        return "\n".join(lines)
    return None


def block(node):
    """블록 하나를 원고 표기로. 되돌려서 같지 않으면 HTML 그대로."""
    if isinstance(node, NavigableString):
        return str(node).strip()
    text = to_markdown(node)
    if text is not None and canon(render(text)) == canon(str(node)):
        return text
    return re.sub(r"\n\s*\n+", "\n", str(node))


def set_key(front, key, value):
    line = f"{key}: {value}"
    if re.search(rf"^{key}:.*$", front, re.M):
        return re.sub(rf"^{key}:.*$", lambda _: line, front, count=1, flags=re.M)
    return front.rstrip("\n") + "\n" + line


def export():
    found = sources()
    count = 0
    for url, path in pages(SITE_DIR):
        article = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser").find("article")
        h1 = article.find("h1").get_text(strip=True)
        lead = article.select_one("header.post-head p.lead")
        date = re.search(r"확인일 (\d{4}-\d{2}-\d{2})", article.select_one("header.post-head").get_text())
        target = found.get(url)
        if target:
            front, _ = split_front(read(target))
        else:
            menu, slug = url.strip("/").split("/")
            target = CONTENT / {"regions": "02-regions"}.get(menu, menu) / f"{slug}.md"
            front = f"id: {slug}\nslug: {slug}\nmenu: {menu}\nurl: {url}\nstatus: 검수"
        front = set_key(front, "title", h1)
        if lead:
            front = set_key(front, "lead", lead.get_text(" ", strip=True))
        if date:
            front = set_key(front, "last_checked", date.group(1))
        hero = article.select_one("figure.hero img")
        if hero and url == "/regions/winter/":
            front = set_key(front, "thumbnail", "/img/winter-hub.jpg")
            front = set_key(front, "thumbnail_alt", hero.get("alt", h1))
        body = "\n\n".join(filter(None, (block(n) for n in body_nodes(article))))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"---\n{front}\n---\n\n{body}\n", encoding="utf-8", newline="\n")
        count += 1
    print(f"{count} pages exported")


def apply(site):
    found = sources()
    count = 0
    for url, path in pages(site):
        source = found.get(url)
        if not source:
            raise SystemExit(f"원고 없음: {url}")
        front, body = split_front(read(source))
        meta = meta_of(front)
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        article = soup.find("article")
        head = article.select_one("header.post-head")
        head.find("h1").string = meta["title"]
        lead = head.select_one("p.lead")
        if lead and meta.get("lead"):
            lead.string = meta["lead"]
        for span in head.select(".meta span"):
            if span.get_text().startswith("확인일") and meta.get("last_checked"):
                span.string = f"확인일 {meta['last_checked']}"
        for node in list(article.children):
            classes = node.get("class", []) if isinstance(node, Tag) else []
            keep = isinstance(node, Tag) and (
                (node.name == "ol" and "crumbs" in classes)
                or (node.name == "header" and "post-head" in classes)
                or (node.name == "figure" and "hero" in classes))
            if not keep:
                node.extract()
        article.append(BeautifulSoup("\n" + render(body) + "\n", "html.parser"))
        path.write_text(str(soup), encoding="utf-8", newline="\n")
        count += 1
    print(f"{count} pages built")


def polish(project):
    subprocess.check_call([sys.executable, str(project / "scripts" / "polish_site.py")])


def check():
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "site"
        shutil.copytree(PROJECT / "scripts", copy / "scripts", ignore=shutil.ignore_patterns("__pycache__", "desktop.ini"))
        shutil.copytree(PROJECT / "01-config", copy / "01-config")
        shutil.copytree(SITE_DIR, copy / "06-site")
        apply(copy / "06-site")
        polish(copy)
        differ = []
        for url, path in pages(SITE_DIR):
            old = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
            new = BeautifulSoup((copy / "06-site" / url.strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
            for tag in ("article", "title", "footer"):
                if canon(str(old.find(tag))) != canon(str(new.find(tag))):
                    differ.append(f"{url} <{tag}>")
        print(f"different: {len(differ)}")
        for item in differ:
            print("  " + item)
        return 1 if differ else 0


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    if command == "export":
        export()
    elif command == "build":
        apply(SITE_DIR)
        polish(PROJECT)
    else:
        sys.exit(check())
