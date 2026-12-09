"""Exercise the single-source organisation/room links with temporary content."""

from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent.parent


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.current = None
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current = dict(attrs)
            self.current["text"] = ""
            self.links.append(self.current)

    def handle_endtag(self, tag):
        if tag == "a":
            self.current = None

    def handle_data(self, data):
        if self.current is not None:
            self.current["text"] += data

    def links_with_class(self, name):
        return [link for link in self.links if name in link.get("class", "").split()]


class OrganisationRoomTests(unittest.TestCase):
    def build(self, entries, success=True, available_room=False):
        directory = tempfile.TemporaryDirectory(prefix="606-org-rooms-")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        content = root / "content"
        shutil.copytree(ROOT / "content", content)
        fields = {
            "title": "Organisations", "type": "organisations", "organisations": entries,
            "menus": {"main": {"name": "Organisations", "weight": 20}},
        }
        (content / "organisations.md").write_text(json.dumps(fields) + "\n\nIntroduction.\n")
        if available_room:
            room = {
                "title": "221", "room": "221", "name": "Office", "floor": "main",
                "rental_status": "available", "rental_term": "long-term", "photos": [],
            }
            (content / "spaces/221.md").write_text(json.dumps(room) + "\n\nOffice.\n")
        output = root / "public"
        result = subprocess.run(
            ["hugo", "--minify", "--contentDir", str(content), "--destination", str(output)],
            cwd=ROOT, capture_output=True, text=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            check = subprocess.run(
                [sys.executable, "scripts/check_site.py", str(output)],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return output, result.stdout + result.stderr

    def entry(self, **changes):
        result = {"id": "sample", "name": "Sample organisation",
                  "website": "https://example.org/", "rooms": ["221", "222"]}
        result.update(changes)
        return result

    def renters(self, output, room):
        return Page(output / "spaces" / room / "index.html").links_with_class("room-renter-link")

    def test_links_in_both_directions_and_on_directory_cards(self):
        output, _ = self.build([self.entry()])
        rooms = Page(output / "organisations/index.html").links_with_class("organisation-room")
        self.assertEqual([link["href"] for link in rooms], ["/spaces/221/", "/spaces/222/"])
        for room in ("221", "222"):
            links = self.renters(output, room)
            self.assertEqual(len(links), 1)
            self.assertEqual(links[0]["href"], "/organisations/#organisation-sample")
            self.assertEqual(links[0]["text"].strip(), "Sample organisation")
        self.assertEqual(len(Page(output / "spaces/index.html").links_with_class("room-renter-link")), 2)
        self.assertEqual(self.renters(output, "224"), [])

    def test_removing_a_room_updates_reverse_links(self):
        output, _ = self.build([self.entry(rooms=["221"])])
        self.assertEqual(len(self.renters(output, "221")), 1)
        self.assertEqual(self.renters(output, "222"), [])

    def test_empty_or_missing_assignments_do_not_name_renters(self):
        empty = self.entry(rooms=[])
        missing = self.entry(id="other")
        del missing["rooms"]
        output, _ = self.build([empty, missing])
        self.assertEqual(self.renters(output, "221"), [])
        self.assertEqual(self.renters(output, "222"), [])
        self.assertEqual(Page(output / "organisations/index.html").links_with_class("organisation-room"), [])

    def test_renaming_and_reordering_preserve_permanent_links(self):
        output, _ = self.build([
            self.entry(id="other", name="Other renter", rooms=["222"]),
            self.entry(name="Updated name", rooms=["221"]),
        ])
        link = self.renters(output, "221")[0]
        self.assertEqual(link["href"], "/organisations/#organisation-sample")
        self.assertEqual(link["text"].strip(), "Updated name")
        self.assertEqual(self.renters(output, "222")[0]["href"], "/organisations/#organisation-other")

    def test_shared_room_can_name_multiple_opted_in_entries(self):
        output, _ = self.build([
            self.entry(rooms=["221"]),
            self.entry(id="other", name="Another renter", rooms=["221"]),
        ])
        self.assertEqual(len(self.renters(output, "221")), 2)

    def test_suffix_case_uses_canonical_room_links(self):
        output, _ = self.build([self.entry(rooms=["300a"])])
        link = Page(output / "organisations/index.html").links_with_class("organisation-room")[0]
        self.assertEqual(link["href"], "/spaces/300a/")
        self.assertEqual(link["text"].strip(), "300A")
        self.assertEqual(len(self.renters(output, "300a")), 1)

    def test_renter_names_are_escaped(self):
        name = '<img src="x" onerror="alert(1)">'
        output, _ = self.build([self.entry(name=name, rooms=["221"])])
        self.assertEqual(self.renters(output, "221")[0]["text"].strip(), name)

    def test_invalid_assignments_are_rejected(self):
        for changes, message in [
            ({"rooms": ["999"]}, "no room page for 999"),
            ({"rooms": ["221", "221"]}, "duplicate room 221"),
            ({"rooms": "221"}, "rooms must be a list"),
            ({"id": "Not a valid ID"}, "id must use lowercase letters"),
        ]:
            with self.subTest(changes=changes):
                _, log = self.build([self.entry(**changes)], success=False)
                self.assertIn(message, log)

    def test_duplicate_ids_are_rejected(self):
        _, log = self.build([self.entry(), self.entry(name="Different name")], success=False)
        self.assertIn("duplicate organisation id", log)

    def test_available_rooms_cannot_be_assigned_to_renters(self):
        _, log = self.build([self.entry(rooms=["221"])], success=False, available_room=True)
        self.assertIn("assigned room 221 must be marked rented", log)


if __name__ == "__main__":
    unittest.main()
