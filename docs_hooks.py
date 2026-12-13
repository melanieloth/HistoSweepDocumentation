"""Add section navigation and a file://-compatible search index to the built guide."""

import base64
from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote


PAGES = (
    ("index", "Overview"),
    ("installation", "Installation"),
    ("inputs", "Input Modes & Parameters"),
    ("option1-notebook", "Interactive Notebook"),
    ("option2-command-line", "Command Line Script"),
    ("option3-batch-job", "Batch Job Submission"),
    ("reference", "Pipeline reference"),
)

VOID_TAGS = set("area base br col embed hr img input link meta param source track wbr".split())
SKIP_TAGS = {"button", "nav", "script", "style", "svg"}
BLOCK_TAGS = set("article aside blockquote br dd div dl dt figcaption h1 h2 h3 h4 h5 h6 li p pre small td th tr".split())


def plain_text(parts):
    return " ".join("".join(parts).split())


@dataclass
class Section:
    anchor: str = ""
    heading: list = field(default_factory=list)
    text: list = field(default_factory=list)


class ArticleParser(HTMLParser):
    """Collect the introduction and anchored sections inside the guide's article."""

    def __init__(self):
        super().__init__()
        self.found_article = False
        self.depth = 0
        self.skip_depth = 0
        self.in_heading = False
        self.sections = [Section()]

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if not self.depth and attrs.get("id") != "doc-body":
            return
        if self.depth == 0:
            self.found_article = True
        if tag not in VOID_TAGS:
            self.depth += 1
        if not self.skip_depth and (tag in SKIP_TAGS or attrs.get("aria-hidden") == "true"):
            if tag not in VOID_TAGS:
                self.skip_depth = self.depth
            return
        if self.skip_depth:
            return
        if tag == "h2" and attrs.get("id"):
            self.sections.append(Section(anchor=attrs["id"]))
            self.in_heading = True
        if tag in BLOCK_TAGS:
            self.sections[-1].text.append(" ")
        if tag == "br" and self.in_heading:
            self.sections[-1].heading.append(" ")
        if tag == "img" and attrs.get("alt"):
            self.sections[-1].text.extend((" ", attrs["alt"], " "))

    def handle_endtag(self, tag):
        if not self.depth or tag in VOID_TAGS:
            return
        if self.skip_depth == self.depth:
            self.skip_depth = 0
        if not self.skip_depth:
            if tag == "h2":
                self.in_heading = False
            if tag in BLOCK_TAGS:
                self.sections[-1].text.append(" ")
        self.depth -= 1

    def handle_data(self, data):
        if self.depth and not self.skip_depth:
            self.sections[-1].text.append(data)
            if self.in_heading:
                self.sections[-1].heading.append(data)


def render_page(source, position):
    slug, title = PAGES[position]
    parser = ArticleParser()
    parser.feed(source)
    parser.close()
    if not parser.found_article:
        raise ValueError(f"{slug}.html is missing its doc-body article")

    entries = []
    links = []
    for section in parser.sections:
        heading = plain_text(section.heading)
        fragment = "#" + quote(section.anchor, safe="-._~:") if section.anchor else ""
        entries.append({
            "page": title,
            "section": heading,
            "url": f"{slug}.html{fragment}",
            "text": plain_text(section.text),
        })
        if fragment:
            links.append(f'<a href="{escape(fragment)}">{escape(heading)}</a>')

    current_link = re.compile(rf'<a\b(?=[^>]*\bdata-doc="{slug}")[^>]*>')
    source = current_link.sub(
        lambda match: match[0] if 'aria-current=' in match[0]
        else match[0][:-1] + ' aria-current="page">',
        source,
    )
    toc = ""
    if position and links:
        toc = '<nav class="toc" aria-label="On this page"><p>On this page</p>' + "".join(links) + "</nav>"
    next_page = ""
    if 0 < position < len(PAGES) - 1:
        next_slug, next_title = PAGES[position + 1]
        next_page = (f'<nav class="page-turn" aria-label="Next page"><a href="{next_slug}.html">'
                     f'Next &middot; {escape(next_title)}</a></nav>')
    source = source.replace("<!-- SECTION_NAV -->", toc).replace("<!-- PAGE_NAV -->", next_page)
    return source, entries



def render_worked_notebook(assets):
    """Render the saved cell source and outputs without executing the notebook during publication."""
    notebook = json.loads((assets / "HistoSweep-worked-example.ipynb").read_text(encoding="utf-8"))
    figures = {
        (assets / name).read_bytes(): (name, description)
        for name, description in (
            ("run-input.png", "Input slide and magnified tissue field"),
            ("run-intermediates.png", "Patch variation, ratio and texture decisions"),
            ("run-mask.png", "Final tissue mask and tissue edge overlay"),
        )
    }
    parts = []
    for cell in notebook["cells"]:
        source = "".join(cell["source"]).strip()
        if cell["cell_type"] == "markdown":
            for paragraph in source.split("\n\n"):
                heading = re.match(r"^(#{1,6})\s+(.+)$", paragraph, re.S)
                tag = "h4" if heading else "p"
                body = escape(heading.group(2) if heading else paragraph)
                body = re.sub(r"\x60([^\x60]+)\x60", r"<code>\1</code>", body)
                body = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", body)
                parts.append(f"<{tag}>{body}</{tag}>")
            continue
        if cell["cell_type"] != "code":
            continue
        number = cell["execution_count"]
        parts.append(f'<details class="notebook-input"><summary>Show code · In [{number}]</summary>'
                     f'<pre><code>{escape(source)}</code></pre></details>')
        for output in cell.get("outputs", []):
            if output["output_type"] == "error":
                raise ValueError(f"Worked notebook has an error in cell {number}")
            data = output.get("data", {})
            if "image/png" in data:
                raw = base64.b64decode("".join(data["image/png"]))
                name, description = figures[raw]
                parts.append(f'<figure class="demo-figure"><img src="assets/{name}" alt="{description}"></figure>')
            else:
                value = "".join(output.get("text", data.get("text/plain", "")))
                if value:
                    parts.append(f'<pre class="notebook-output">{escape(value.rstrip())}</pre>')
    return ('<details id="worked-notebook" class="executed-notebook"><summary>Read the full executed notebook</summary>'
            + "".join(parts) + "</details>")


def finish_site(site_dir):
    site = Path(site_dir)
    entries = []
    for position, (slug, _) in enumerate(PAGES):
        path = site / f"{slug}.html"
        source = path.read_text(encoding="utf-8")
        html, sections = render_page(source, position)
        if slug == "tutorial":
            html = html.replace('<div id="worked-notebook"></div>', render_worked_notebook(site / "assets"))
        if html != source:
            path.write_text(html, encoding="utf-8")
        entries.extend(sections)
    assets = site / "assets"
    assets.mkdir(exist_ok=True)
    index = "window.HISTOSWEEP_SEARCH = " + json.dumps(entries, ensure_ascii=False) + ";\n"
    (assets / "search-index.js").write_text(index, encoding="utf-8")


def on_post_build(config, **kwargs):
    finish_site(config.site_dir)


if __name__ == "__main__":
    finish_site(sys.argv[1])
