"""01-config/gallery.json 을 읽어 페이지에 사진 갤러리를 붙입니다. polish_site.py 에서 호출합니다."""
import html
import json
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image

PROJECT = Path(__file__).resolve().parent.parent
SITE_DIR = PROJECT / "06-site"
SRC = PROJECT / "05-assets" / "gallery"
CFG = json.loads((PROJECT / "01-config" / "gallery.json").read_text(encoding="utf-8"))


def ensure(name):
    """원본 PNG에서 작은 사진(640)과 큰 사진(1400) webp를 만든다."""
    out = SITE_DIR / "img" / "gallery"
    out.mkdir(parents=True, exist_ok=True)
    for suffix, width in (("-sm", 640), ("-lg", 1400)):
        target = out / f"{name}{suffix}.webp"
        source = SRC / f"{name}.png"
        if target.exists() and (not source.exists() or target.stat().st_mtime >= source.stat().st_mtime):
            continue
        im = Image.open(source).convert("RGB")
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(target, "WEBP", quality=80, method=6)


def figure(pre, name, href=None):
    ensure(name)
    item = CFG["images"][name]
    title, desc = html.escape(item["title"]), html.escape(item["desc"])
    big = f"{pre}img/gallery/{name}-lg.webp"
    attrs = f'href="{href}"' if href else f'href="{big}" class="shot" data-title="{title}" data-desc="{desc}"'
    return (f'<figure><a {attrs}><img src="{pre}img/gallery/{name}-sm.webp" alt="{title} (AI 생성 예시 이미지)" '
            f'loading="lazy" width="640" height="427"></a><figcaption><b>{title}</b><span>{desc}</span></figcaption></figure>')


def strip_gallery(soup):
    """이미 붙어 있는 갤러리를 지워서 여러 번 실행해도 결과가 같게 한다."""
    for tag in soup.select("section.gallery"):
        tag.decompose()
    for tag in soup.select('script[src$="gallery.js"]'):
        tag.decompose()


def add_gallery(soup, pre, key):
    if key == "":
        cards = "".join(figure(pre, h["id"], f'{pre}{h["page"]}/index.html') for h in CFG["home"])
        block = ('<section class="section gallery gallery-home"><div class="section-head"><div>'
                 '<h2>사진으로 둘러보는 일본</h2><p>마음에 드는 장면을 누르면 해당 글로 이동합니다.</p></div></div>'
                 f'<div class="gallery-grid">{cards}</div><p class="gallery-note">{CFG["note"]}</p></section>')
        sections = soup.find("main").find_all("section", class_="section", recursive=False)
        sections[0].insert_after(BeautifulSoup(block, "html.parser"))
        return
    page = CFG["pages"].get(key)
    article = soup.find("article")
    if not page or article is None:
        return
    shots = "".join(figure(pre, name) for name in page["ids"])
    count = len(page["ids"])
    block = BeautifulSoup(
        f'<section class="gallery n{count}" aria-label="사진"><p class="gallery-title">사진으로 보는 {html.escape(page["label"])}</p>'
        f'<div class="gallery-grid">{shots}</div><p class="gallery-note">{CFG["note"]} 사진을 누르면 크게 볼 수 있습니다.</p></section>'
        f'<script src="{pre}gallery.js" defer></script>', "html.parser")
    first = article.find("h2", recursive=False)
    if "/" in key and first is not None:
        first.insert_before(block)
        return
    fine = article.find("section", class_="fineprint", recursive=False)
    if fine is not None:
        fine.insert_before(block)
    else:
        article.append(block)
