"""Exercise editable organisation lists with temporary content: python3 scripts/test_organisations.py."""

from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent.parent


class OrganisationPage(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.names = []
        self.websites = []
        self.text = []
        self.tags = []
        self.in_name = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        classes = attrs.get("class", "").split()
        if tag == "h2" and "organisation-name" in classes:
            self.names.append("")
            self.in_name = True
        if tag == "a" and "organisation-website" in classes:
            self.websites.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_name = False

    def handle_data(self, data):
        self.text.append(data)
        if self.in_name:
            self.names[-1] += data


class OrganisationTests(unittest.TestCase):
    def build(self, entries):
        with tempfile.TemporaryDirectory(prefix="606-organisations-") as directory:
            root = Path(directory)
            content = root / "content"
            shutil.copytree(ROOT / "content", content)
            fields = {
                "title": "Organisations at 606",
                "description": "An editable list.",
                "type": "organisations",
                "menus": {"main": {"name": "Organisations", "weight": 20}},
                "organisations": entries,
                "closing_text": "Closing text: [Find us](/visit/).",
            }
            # JSON front matter keeps these fixtures independent of YAML libraries.
            (content / "organisations.md").write_text(
                json.dumps(fields) + "\n\nIntroduction text.\n"
            )
            output = root / "public"
            for command in [
                ["hugo", "--minify", "--contentDir", str(content), "--destination", str(output)],
                [sys.executable, "scripts/check_site.py", str(output)],
            ]:
                result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return OrganisationPage((output / "organisations/index.html").read_text())

    def test_add_edit_and_reorder(self):
        entries = [
            {"name": "New group", "website": "https://new.example.org/"},
            {"name": "Second group updated", "website": "https://updated.example.org/",
             "description": "Updated description."},
            {"name": "First group", "website": "https://first.example.org/"},
        ]
        page = self.build(entries)
        self.assertEqual(page.names, [entry["name"] for entry in entries])
        self.assertEqual(page.websites, [entry["website"] for entry in entries])
        text = " ".join(" ".join(page.text).split())
        self.assertIn("Updated description.", text)
        self.assertLess(text.index("Introduction text."), text.index("New group"))
        self.assertGreater(text.index("Closing text:"), text.index("First group"))

    def test_remove_entries(self):
        page = self.build([{"name": "Remaining group", "website": "https://remaining.example.org/"}])
        self.assertEqual(page.names, ["Remaining group"])
        self.assertEqual(page.websites, ["https://remaining.example.org/"])

    def test_empty_list(self):
        page = self.build([])
        self.assertEqual(page.names, [])
        self.assertEqual(page.websites, [])
        self.assertIn("Closing text:", " ".join(page.text))

    def test_plain_text_is_escaped(self):
        name = '<img src="x" onerror="alert(1)">'
        description = "<script>alert(1)</script>"
        page = self.build([
            {"name": name, "website": "https://example.org/", "description": description},
            {"name": name, "website": "https://other.example.org/"},
        ])
        self.assertEqual(page.names, [name, name])
        self.assertIn(description, " ".join(page.text))
        self.assertNotIn("script", page.tags)
        self.assertNotIn("img", page.tags)


if __name__ == "__main__":
    unittest.main()
