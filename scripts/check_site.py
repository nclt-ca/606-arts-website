"""Smoke-test a built local draft: python3 scripts/check_site.py [output-dir]."""

from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.text = []
        self.main_nav_links = []
        self.in_main_nav = False
        self.in_footer = False
        self.footer_links = []
        self.footer_text = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == "nav" and attrs.get("aria-label") == "Main navigation":
            self.in_main_nav = True
        if tag == "a" and self.in_main_nav:
            self.main_nav_links.append(attrs.get("href"))
        if tag == "footer":
            self.in_footer = True
        if tag == "a" and self.in_footer:
            self.footer_links.append(attrs.get("href"))

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_main_nav = False
        if tag == "footer":
            self.in_footer = False

    def handle_data(self, data):
        self.text.append(data)
        if self.in_footer:
            self.footer_text.append(data)

    def elements(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]


root = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
required = ["index.html", "about/index.html", "organisations/index.html", "visit/index.html",
            "spaces/index.html"]
for name in required:
    assert (root / name).is_file(), f"Missing built page: {name}"

# Check the deployed font files and CSS together, not just the source files.
stylesheets = [root / urlsplit(link["href"]).path.lstrip("/")
               for link in Page(root / "index.html").elements("link")
               if link.get("rel") == "stylesheet" and link.get("href", "").startswith("/css/main.")]
assert len(stylesheets) == 1, "Expected one linked brand stylesheet"
css = stylesheets[0].read_text()
faces = re.findall(r"@font-face\s*\{([^}]+)\}", css)
for filename, weight, style in [
    ("Area-Regular.otf", 400, "normal"),
    ("Area-Semibold.otf", 600, "normal"),
    ("Area-RegularItalic.otf", 400, "italic"),
]:
    font = root / "fonts" / filename
    assert font.is_file(), f"Missing deployed font: {filename}"
    assert font.read_bytes()[:4] == b"OTTO", f"Invalid OpenType font: {filename}"
    matches = [face for face in faces if f"/fonts/{filename}" in face]
    assert len(matches) == 1, f"Missing or duplicate font declaration: {filename}"
    face = matches[0]
    for prop, value in [("font-weight", str(weight)), ("font-style", style),
                        ("font-display", "swap")]:
        assert re.search(rf"{prop}\s*:\s*{value}\s*(?:;|$)", face), (filename, prop)
assert re.search(r'--font-brand\s*:\s*[\'\"]?Area[\'\"]?\s*,\s*Arial\s*,\s*sans-serif', css), \
    "Area must be the primary font, with Arial and sans-serif fallbacks"

paths = sorted(root.rglob("*.html"))
for path in paths:
    if path.is_relative_to(root / "budget"):
        # Standalone, password-protected budget model (see docs/budget.md), not a site page:
        # it only needs the publication guard.
        assert any(m.get("name") == "robots" and m.get("content") == "noindex, nofollow"
                   for m in Page(path).elements("meta")), f"{path}: missing publication guard"
        continue
    page = Page(path)
    assert len(page.elements("h1")) == 1, f"{path}: expected one H1"
    assert len(page.elements("main")) == 1, f"{path}: expected one main landmark"
    assert page.elements("footer"), f"{path}: missing footer"
    assert "https://app.pagescms.org/github/nclt-ca/606-arts-website/main" in page.footer_links, \
        f"{path}: missing direct Pages CMS editing link"
    footer_text = " ".join("".join(page.footer_text).split())
    assert "Edit this site" in footer_text, f"{path}: missing editor link label"
    acknowledgement = (
        "We are committed to decolonization, acknowledging that this land we call home is the "
        "traditional unceded territory of the Ktunaxa Nation, Sn̓ʕaýckstx (Sinixt) Nation, "
        "and Syilx Okanagan Peoples. We also recognize the Métis people who call this region home."
    )
    assert acknowledgement in footer_text, f"{path}: missing land acknowledgement or Indigenous spelling"
    assert any(a.get("href") == "#main" for a in page.elements("a")), path
    assert any(n.get("aria-label") == "Main navigation" for n in page.elements("nav")), path
    assert "https://nclt.ca/" not in page.main_nav_links, f"{path}: NCLT is still in the main nav"
    assert any(m.get("name") == "robots" and m.get("content") == "noindex, nofollow"
               for m in page.elements("meta")), f"{path}: missing publication guard"
    assert not page.elements("form"), f"{path}: unexpected form"
    if not path.is_relative_to(root / "spaces"):
        assert not page.elements("script"), path
        if path != root / "index.html":
            assert not page.elements("img"), path
    for script in page.elements("script"):
        assert script.get("src", "").startswith("/js/spaces."), f"{path}: unexpected script"
        assert script.get("integrity"), f"{path}: script must have an integrity hash"
    for image in page.elements("img"):
        assert image.get("alt"), f"{path}: image needs a description"
        assert image.get("width") and image.get("height"), f"{path}: image needs dimensions"
    ids = [a["id"] for _, a in page.tags if "id" in a]
    assert len(ids) == len(set(ids)), f"{path}: duplicate IDs"
    for _, attrs in page.tags:
        for target in attrs.get("aria-labelledby", "").split():
            assert target in ids, f"{path}: missing accessible label {target}"
    assert any(a.get("href") == "https://nclt.ca/" for a in page.elements("a")), path
    active = [a for a in page.elements("a") if a.get("aria-current") == "page"]
    if str(path.relative_to(root)) in required[1:]:
        expected = "/" + str(path.parent.relative_to(root)) + "/"
        assert len(active) == 1 and active[0]["href"] == expected, (path, active)
    if path == root / "index.html":
        assert not active, "Homepage must not highlight an inner-page menu link"
        assert any("hero-section" in a.get("class", "").split() for _, a in page.tags)
        photos = [a for a in page.elements("figure")
                  if "home-building-photo" in a.get("class", "").split()]
        assert len(photos) == len(page.elements("img")) == 1, "Expected one homepage building photo"
        image = page.elements("img")[0]
        assert image.get("srcset") and image.get("sizes"), "Homepage photo needs responsive sources"
        assert image.get("loading") == "eager", "Don't delay the prominent homepage photo"
        assert any(t.strip().startswith("Photo:") for t in page.text), "Missing homepage photo credit"
        classes = [c for _, a in page.tags for c in a.get("class", "").split()]
        assert classes.index("hero-section") < classes.index("home-building-photo") < \
            classes.index("home-intro"), "Homepage photo must sit between hero and introduction"
    for tag, attrs in page.tags:
        for name in attrs:
            assert not name.lower().startswith("on"), f"{path}: inline event handler"
        attribute = "src" if tag in ("img", "script") else "href"
        if tag not in ("a", "link", "img", "image", "script") or attribute not in attrs:
            continue
        reference = attrs[attribute]
        url = urlsplit(reference)
        if url.scheme or url.netloc:
            assert tag not in ("img", "image", "script") and attrs.get("rel") != "stylesheet", \
                f"{path}: styles, scripts and images must be local"
            continue
        if url.path:
            target = (root / unquote(url.path).lstrip("/") if url.path.startswith("/")
                      else path.parent / unquote(url.path))
            if target.is_dir():
                target = target / "index.html"
        else:
            target = path
        assert target.is_file(), f"{path}: broken asset/link {reference}"
        if url.fragment:
            target_ids = [a.get("id") for _, a in Page(target).tags]
            assert unquote(url.fragment) in target_ids, f"{path}: broken fragment {reference}"

organisations = Page(root / "organisations/index.html")
assert len([a for a in organisations.elements("div")
            if "organisation-list" in a.get("class", "").split()]) == 1, "Missing organisation list"
entries = [a for a in organisations.elements("section")
           if "organisation" in a.get("class", "").split()]
names = [a for a in organisations.elements("h2")
         if "organisation-name" in a.get("class", "").split()]
websites = [a for a in organisations.elements("a")
            if "organisation-website" in a.get("class", "").split()]
assert len(entries) == len(names) == len(websites), "Incomplete organisation entries"
for website in websites:
    url = urlsplit(website.get("href", ""))
    assert url.scheme in ("https", "http") and url.netloc, "Invalid organisation website"
# Names, URLs, order, and list length are editorial choices, not publication guards.
visit = Page(root / "visit/index.html")
assert "606 Victoria Street" in " ".join(visit.text)
assert any(a.get("href") == "mailto:hello@nclt.ca" for a in visit.elements("a")), "Missing space enquiry email"
about = Page(root / "about/index.html")
assert "The building" not in [t.strip() for t in about.text], "Redundant building section remains"
print(f"Passed: {len(paths)} pages; structure, navigation, links, local assets, and publication guard.")
