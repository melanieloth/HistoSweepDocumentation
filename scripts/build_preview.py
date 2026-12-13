"""Export a built HistoSweep guide as a portable, offline HTML document."""

import argparse
import base64
from functools import lru_cache
from html import escape
from html.parser import HTMLParser
import json
import mimetypes
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from check_site import PAGES


ARTICLE = re.compile(r'(<article id="doc-body"[^>]*>)(.*?)(</article>)', re.S)


def anchor(page, fragment=""):
    return "#" + Path(page).stem + ("--" + fragment if fragment else "")


@lru_cache(maxsize=None)
def data_url(site, filename):
    path = (site / unquote(filename)).resolve()
    if not path.is_relative_to(site / "assets"):
        raise ValueError(f"Unexpected local asset path: {filename}")
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


class LocalLinks(HTMLParser):
    """Embed local files and point links at the matching section of this document."""

    def __init__(self, site, page=None):
        super().__init__(convert_charrefs=False)
        self.site = site
        self.page = page
        self.parts = []

    def handle_starttag(self, tag, attrs):
        original = dict(attrs)
        updated = original.copy()
        if self.page:
            if "id" in original:
                updated["id"] = anchor(self.page, original["id"])[1:]
            if "aria-labelledby" in original:
                updated["aria-labelledby"] = " ".join(
                    anchor(self.page, value)[1:] for value in original["aria-labelledby"].split()
                )
        if "data-doc" in original:
            updated.pop("aria-current", None)
        for name in ("src", "href"):
            if name not in original:
                continue
            url = urlsplit(original[name])
            if url.scheme or url.netloc:
                continue
            if url.path in PAGES or (not url.path and self.page):
                updated[name] = anchor(url.path or self.page, url.fragment)
            elif url.path.startswith("assets/"):
                updated[name] = data_url(self.site, url.path)
                if tag == "a":
                    updated.setdefault("download", Path(url.path).name)
                if tag == "img" and url.path == "assets/demo-detail.jpg":
                    updated["data-grid-src"] = data_url(self.site, "assets/demo-grid.jpg")
            elif url.path:
                raise ValueError(f"Unresolved preview link: {original[name]}")
        if original == updated:
            self.parts.append(self.get_starttag_text())
        else:
            attributes = "".join(
                f' {key}="{escape(value, quote=True)}"' if value is not None else f" {key}"
                for key, value in updated.items()
            )
            self.parts.append(f"<{tag}{attributes}>")

    def handle_startendtag(self, tag, attrs):
        # Preserve self-closing SVG elements.
        self.handle_starttag(tag, attrs)
        if not self.parts[-1].endswith("/>"):
            self.parts[-1] = self.parts[-1][:-1] + "/>"

    def handle_endtag(self, tag):
        self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        self.parts.append(data)

    def handle_entityref(self, name):
        self.parts.append(f"&{name};")

    def handle_charref(self, name):
        self.parts.append(f"&#{name};")

    def handle_decl(self, decl):
        self.parts.append(f"<!{decl}>")

    def handle_comment(self, data):
        self.parts.append(f"<!--{data}-->")

    def convert(self, html):
        self.feed(html)
        self.close()
        return "".join(self.parts)


PORTABLE_CSS = """
.preview-page { scroll-margin-top: calc(var(--header-height) + 16px); }
.preview-page + .preview-page { margin-top: 4rem; padding-top: 2.5rem; border-top: 1px solid var(--border); }
.preview-page > h1 + p { color: var(--muted); font-size: 1.12rem; max-width: 75ch; }
.preview-page > p, .preview-page > ol, .preview-page > ul { max-width: 84ch; }
@media print { .preview-page + .preview-page { break-before: page; } }
"""


def build_preview(site, output):
    site = site.resolve()
    sections = []
    for page in PAGES:
        html = (site / page).read_text(encoding="utf-8")
        article = ARTICLE.search(html)
        if not article:
            raise ValueError(f"Missing article in {page}")
        if page == "index.html":
            shell = html[:article.start(2)] + "<!--PREVIEW_ARTICLES-->" + html[article.end(2):]
        body = LocalLinks(site, page).convert(article.group(2))
        sections.append(f'<section class="preview-page" id="{Path(page).stem}">{body}</section>')

    shell = re.sub(r'<title>.*?</title>', '<title>HistoSweep tutorial</title>', shell)
    shell = re.sub(r'<div class="breadcrumb">.*?</div>', '', shell, flags=re.S)
    shell = shell.replace('<link rel="stylesheet" href="assets/site.css">', '<!--PREVIEW_STYLE-->')
    shell = re.sub(r'<script defer src="assets/[^"]+"></script>', '', shell)
    shell = LocalLinks(site).convert(shell)
    css = (site / "assets/site.css").read_text(encoding="utf-8")
    shell = shell.replace("<!--PREVIEW_STYLE-->", f"<style>{css}\n{PORTABLE_CSS}</style>")
    shell = shell.replace("<!--PREVIEW_ARTICLES-->", "\n".join(sections))

    raw_search = (site / "assets/search-index.js").read_text(encoding="utf-8").strip()
    entries = json.loads(raw_search.removeprefix("window.HISTOSWEEP_SEARCH = ").removesuffix(";"))
    for entry in entries:
        url = urlsplit(entry["url"])
        entry["url"] = anchor(url.path, url.fragment)
    search_json = json.dumps(entries, ensure_ascii=False).replace("<", r"\u003c")
    script = (site / "assets/site.js").read_text(encoding="utf-8")
    shell = shell.replace("</body>", f"<script>window.HISTOSWEEP_SEARCH = {search_json};\n{script}</script>\n</body>")
    output.write_text(shell, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="built site directory")
    parser.add_argument("output", type=Path, help="output HTML file")
    args = parser.parse_args()
    build_preview(args.site, args.output)
