"""Small release gate for the static site and its local resources."""

from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.fragments = []
        self.resources = []
        self.external_blank_errors = []
        self.images_without_alt = []
        self.h1_count = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "h1":
            self.h1_count += 1
        if tag == "img" and "alt" not in a:
            self.images_without_alt.append(a.get("src", "<missing src>"))
        if tag == "a":
            href = a.get("href", "")
            if href.startswith("#") and len(href) > 1:
                self.fragments.append(href[1:])
            if a.get("target") == "_blank" and not {"noopener", "noreferrer"}.issubset(set(a.get("rel", "").split())):
                self.external_blank_errors.append(href)
        for key in ("src", "href", "poster"):
            value = a.get(key, "")
            if not value or value.startswith(("#", "data:", "mailto:", "tel:")):
                continue
            parsed = urlsplit(value)
            if parsed.scheme or parsed.netloc:
                continue
            self.resources.append(parsed.path)


def check(page):
    parser = PageParser()
    parser.feed((ROOT / page).read_text(encoding="utf-8"))
    missing_resources = sorted({path for path in parser.resources if not (ROOT / path).is_file()})
    missing_fragments = sorted(set(parser.fragments) - parser.ids)
    errors = {
        "missing resources": missing_resources,
        "missing fragment targets": missing_fragments,
        "images without alt": parser.images_without_alt,
        "unsafe new-tab links": parser.external_blank_errors,
    }
    if page == "index.html" and parser.h1_count != 1:
        errors["h1 count"] = parser.h1_count
    return {key: value for key, value in errors.items() if value}


if __name__ == "__main__":
    pages = ("index.html", "routes.html", "planner.html", "about.html", "contact.html", "privacy.html")
    failures = {page: issues for page in pages if (issues := check(page))}
    routes = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    missing_images = [route[key] for route in routes for key in ("image", "imageSmall") if not (ROOT / route[key]).is_file()]
    if missing_images:
        failures["route images"] = missing_images
    if failures:
        raise SystemExit(str(failures))
    print("Static site checks passed: resources, anchors, images, new-tab links and H1.")
