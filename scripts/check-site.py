#!/usr/bin/env python3
"""Validate the two Pages entry points and the links/assets served by site/."""
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree
import sys

import html5lib

ROOT = Path(__file__).resolve().parents[1] / "site"
BASE = "https://vidplabs.github.io/"
CDN = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css"
URL_ATTRS = {"a": "href", "link": "href", "script": "src", "img": "src"}
NAMESPACE = "{http://www.w3.org/1999/xhtml}"


def parse(path):
    parser = html5lib.HTMLParser()
    doc = parser.parse(path.read_text(encoding="utf-8"))
    assert not parser.errors, f"{path.name}: {parser.errors}"
    assert doc.get("lang"), f"Missing lang on {path.name}"
    return doc


def ids(doc):
    names = [element.get("id") for element in doc.iter() if element.get("id")]
    assert len(names) == len(set(names)), "Duplicate HTML ids"
    return set(names)


def check_url(source, value, pages):
    address = urlsplit(urljoin(BASE + source.name, value))
    assert address.scheme == "https" and address.netloc, f"Invalid URL: {value}"
    if address.netloc != urlsplit(BASE).netloc:
        return
    target = (ROOT / unquote(address.path.lstrip("/"))).resolve()
    if target.is_dir():
        target /= "index.html"
    assert target.is_relative_to(ROOT) and target.is_file(), f"Broken site URL: {value}"
    if address.fragment and target.suffix == ".html":
        assert unquote(address.fragment) in ids(pages[target]), f"Unknown anchor: {value}"


def main():
    pages = {path: parse(path) for path in sorted(ROOT.glob("*.html"))}
    home = pages[ROOT / "index.html"]
    error_page = pages[ROOT / "404.html"]
    for path, doc in pages.items():
        ids(doc)
        for tag, attribute in URL_ATTRS.items():
            for element in doc.iter(NAMESPACE + tag):
                value = element.get(attribute)
                assert value, f"{path.name}: missing {attribute} on {tag}"
                check_url(path, value, pages)
        for element in doc.iter(NAMESPACE + "meta"):
            if element.get("property") == "og:image" or element.get("name") == "twitter:image":
                check_url(path, element.get("content"), pages)

    links = list(home.iter(NAMESPACE + "link"))
    assert [e.get("href") for e in links if e.get("rel") == "canonical"] == [BASE]
    stylesheet = [e for e in links if e.get("href") == CDN]
    assert len(stylesheet) == 1 and stylesheet[0].get("crossorigin") == "anonymous"
    integrity = stylesheet[0].get("integrity", "")
    assert integrity.startswith("sha512-") and len(integrity) == 95
    assert any(e.get("href") == "/" for e in error_page.iter(NAMESPACE + "a"))
    assert f"Sitemap: {BASE}sitemap.xml" in (ROOT / "robots.txt").read_text()
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    assert [e.text for e in sitemap.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")] == [BASE]
    print(integrity if "--print-integrity" in sys.argv else "HTML and site links verified.")


if __name__ == "__main__":
    main()
