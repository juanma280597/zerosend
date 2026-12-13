import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree


DIST = Path("dist")
ORIGIN = "https://seo.zerosend.test"
ROUTES = ("/", "/tools/image-compressor")


class CanonicalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link" and "canonical" in attributes.get("rel", "").lower().split():
            self.urls.append(attributes.get("href"))


class BuiltSiteSEO(unittest.TestCase):
    def test_canonical_links(self):
        for route in ROUTES:
            with self.subTest(route=route):
                links = CanonicalLinks()
                links.feed((DIST / route.lstrip("/") / "index.html").read_text("utf-8"))
                self.assertEqual(links.urls, [ORIGIN + route])

    def test_robots_sitemap(self):
        lines = (DIST / "robots.txt").read_text("utf-8").splitlines()
        urls = []
        for line in lines:
            field, _, value = line.partition(":")
            if field.strip().lower() == "sitemap":
                urls.append(value.strip())
        self.assertEqual(urls, [ORIGIN + "/sitemap.xml"])

    def test_sitemap_locations(self):
        root = ElementTree.parse(DIST / "sitemap.xml").getroot()
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        entries = root.findall("sm:url", ns)
        locations = []
        for entry in entries:
            nodes = entry.findall("sm:loc", ns)
            self.assertEqual(len(nodes), 1)
            location = (nodes[0].text or "").strip()
            parsed = urlsplit(location)
            self.assertEqual((parsed.scheme, parsed.netloc), ("https", urlsplit(ORIGIN).netloc), location)
            locations.append(location)
        for route in ROUTES:
            self.assertIn(ORIGIN + route, locations)


if __name__ == "__main__":
    unittest.main()
