"""Test the editable homepage photo: python3 scripts/test_homepage.py."""

from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent.parent


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.text = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)


class HomepageTests(unittest.TestCase):
    def build(self, changes=None, success=True):
        directory = tempfile.TemporaryDirectory(prefix="606-homepage-test-")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        content = root / "content"
        shutil.copytree(ROOT / "content", content)
        if changes is not None:
            photo = {"image": "images/building/exterior.webp",
                     "alt": "The building exterior.", "credit": "Test photographer"}
            photo.update(changes)
            fields = {"title": "606 Art Space", "building_photo": photo}
            (content / "_index.md").write_text(json.dumps(fields) + "\n\nWelcome to 606.\n")
        output = root / "public"
        result = subprocess.run(
            ["hugo", "--minify", "--contentDir", str(content), "--destination", str(output)],
            cwd=ROOT, capture_output=True, text=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return output, result

    def test_homepage_has_one_local_responsive_photo_with_credit(self):
        output, _ = self.build()
        page = Page(output / "index.html")
        images = [a for tag, a in page.tags if tag == "img"]
        self.assertEqual(len(images), 1)
        image = images[0]
        self.assertTrue(image["alt"])
        self.assertEqual(image["loading"], "eager")
        self.assertGreater(int(image["width"]), 0)
        self.assertGreater(int(image["height"]), 0)
        self.assertEqual(image["sizes"], "(min-width: 90rem) 1440px, 100vw")
        self.assertTrue((output / image["src"].lstrip("/")).is_file())
        sources = [source.strip().split() for source in image["srcset"].split(",")]
        self.assertEqual([width for _, width in sources], ["640w", "1280w", "2400w"])
        for source, _ in sources:
            self.assertTrue(source.startswith("/images/building/"))
            self.assertTrue((output / source.lstrip("/")).is_file())
        self.assertTrue(any(text.strip().startswith("Photo:") for text in page.text))
        self.assertFalse(any(tag == "script" for tag, _ in page.tags))

    def test_photo_description_and_credit_are_editable_and_escaped(self):
        attack = '<img src="x" onerror="alert(1)">'
        output, _ = self.build({"alt": attack, "credit": attack})
        page = Page(output / "index.html")
        images = [a for tag, a in page.tags if tag == "img"]
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0]["alt"], attack)
        self.assertNotIn("onerror", images[0])
        self.assertIn("Photo: " + attack, " ".join(page.text))

    def test_missing_photo_is_rejected(self):
        _, result = self.build({"image": "images/building/missing.webp"}, success=False)
        self.assertIn("must reference an existing JPEG, PNG or WebP image",
                      result.stdout + result.stderr)

    def test_non_image_is_rejected(self):
        _, result = self.build({"image": "js/spaces.js"}, success=False)
        self.assertIn("must reference an existing JPEG, PNG or WebP image",
                      result.stdout + result.stderr)

    def test_missing_alt_or_credit_is_rejected(self):
        for field in ("alt", "credit"):
            with self.subTest(field=field):
                _, result = self.build({field: ""}, success=False)
                self.assertIn("requires image, alt and credit", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
