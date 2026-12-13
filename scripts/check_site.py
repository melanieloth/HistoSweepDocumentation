"""Check a built tutorial using only the Python standard library."""

import argparse
import base64
import binascii
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


PAGES = (
    "index.html",
    "installation.html",
    "inputs.html",
    "option1-notebook.html",
    "option2-command-line.html",
    "option3-batch-job.html",
    "reference.html",
)
BASE = "https://preview.invalid/project/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.images = []
        self.downloads = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for attribute in ("src", "href"):
            if attrs.get(attribute):
                self.links.append(attrs[attribute])
        if tag == "a" and "download" in attrs and attrs.get("href"):
            self.downloads.append(attrs["href"])
        if tag == "img" and attrs.get("src"):
            self.images.append(attrs["src"])


def resolve_local(page, link):
    """Resolve a link from a host subdirectory, without making a network request."""
    if urlsplit(link).scheme or urlsplit(link).netloc:
        return None
    url = urlsplit(urljoin(BASE + page, link))
    prefix = urlsplit(BASE).path
    path = unquote(url.path)
    if not path.startswith(prefix) or ".." in path.split("/") or "\\" in path:
        raise ValueError(f"{page}: {link!r} escapes the project URL")
    relative = path[len(prefix):]
    if not relative or relative.endswith("/"):
        relative += "index.html"
    return relative, unquote(url.fragment)


def check_site(site):
    pages = {name: Page(site / name) for name in PAGES}

    def check_link(page, link):
        resolved = resolve_local(page, link)
        if resolved is None:
            return
        target, fragment = resolved
        if not (site / target).is_file():
            raise ValueError(f"{page}: missing {link!r}")
        if fragment and target in pages and fragment not in pages[target].ids:
            raise ValueError(f"{page}: missing anchor in {link!r}")

    for name, page in pages.items():
        for link in page.links:
            check_link(name, link)

    check_link("index.html", "assets/demo-grid.jpg")

    script = (site / "assets/search-index.js").read_text(encoding="utf-8").strip()
    prefix = "window.HISTOSWEEP_SEARCH = "
    if not script.startswith(prefix) or not script.endswith(";"):
        raise ValueError("Unexpected search index format")
    entries = json.loads(script[len(prefix):-1])
    indexed_pages = set()
    for entry in entries:
        link = entry["url"]
        resolved = resolve_local("index.html", link)
        if resolved is None or resolved[0] not in pages:
            raise ValueError(f"Search result points outside the tutorial: {link!r}")
        check_link("index.html", link)
        indexed_pages.add(resolved[0])
    if indexed_pages != set(PAGES):
        raise ValueError(f"Missing pages in search: {sorted(set(PAGES) - indexed_pages)}")
    print(f"OK: {len(pages)} pages, local links, and {len(entries)} search entries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, default=Path("site"), nargs="?", help="built site directory")
    try:
        check_site(parser.parse_args().site)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Site check failed: {error}\n")