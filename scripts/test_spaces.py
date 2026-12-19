"""Test editable rental details, maps and photo rendering: python3 scripts/test_spaces.py."""

from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit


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

    def elements(self, tag, class_name=None):
        return [attrs for name, attrs in self.tags if name == tag and
                (not class_name or class_name in attrs.get("class", "").split())]


class SpaceTests(unittest.TestCase):
    def build(self, changes=None, remove=None, success=True):
        directory = tempfile.TemporaryDirectory(prefix="606-spaces-test-")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        content = root / "content"
        shutil.copytree(ROOT / "content", content)
        if changes is not None:
            fields = {
                "title": "311", "description": "An editable space.",
                "room": "311", "name": "Multipurpose studio", "floor": "upper",
                "rental_term": "short-term", "rental_status": "available",
                "photos": [], "features": [], "draft_details": True,
            }
            fields.update(changes)
            (content / "spaces/311.md").write_text(
                json.dumps(fields) + "\n\nEdited description for this space.\n"
            )
        if remove:
            (content / "spaces" / f"{remove}.md").unlink()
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

    def assert_map_points(self, floor_id, cases):
        # Coordinates are relative to the cropped floor plan.
        floor = next(f for f in json.loads((ROOT / "data/floors.json").read_text())
                     if f["id"] == floor_id)

        def contains(points, x, y):
            vertices = [tuple(map(float, point.split(","))) for point in points.split()]
            inside = False
            previous = vertices[-1]
            for current in vertices:
                x1, y1 = previous
                x2, y2 = current
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    inside = not inside
                previous = current
            return inside

        for x, y, expected in cases:
            with self.subTest(floor=floor_id, point=(x, y)):
                matches = [number for number, geometry in floor["rooms"].items()
                           if contains(geometry["points"], x, y)]
                self.assertEqual(matches, [expected] if expected else [])

    def test_lower_studios_follow_walls_and_exclude_adjacent_rooms(self):
        self.assert_map_points("lower", [
            # 100 extends past the sinks and double doors to the outside wall.
            (155, 218, "100"), (211, 272, "100"), (271, 170, "100"),
            (340, 149, "100"), (452, 164, "100"), (456, 271, "100"),
            (320, 154, "100"), (347, 131, None), (409, 143, None),
            (170, 254, None), (132, 216, "104"), (72, 217, "105"),
            # 108 follows the diagonal up to the doorway, not into the side rooms.
            (294, 298, "108"), (308, 321, "108"), (271, 345, "108"),
            (269, 395, "108"), (367, 331, "108"), (326, 303, None),
            (405, 367, None), (244, 345, "106"), (431, 482, None),
            # 110 spans both side walls without covering the stairs or hallway.
            (338, 625, "110"), (444, 625, "110"), (330, 625, None), (365, 578, None),
        ])

    def test_main_office_outlines_include_door_side_floor_areas(self):
        self.assert_map_points("main", [
            (660, 750, "221"), (715, 710, "221"),
            (675, 815, "222"), (675, 855, "222"),
            (655, 900, "223"),
            (620, 850, "224"), (590, 900, "224"),
            (658, 820, None), (655, 850, None),
        ])

    def test_upper_studios_follow_walls_and_exclude_adjacent_spaces(self):
        self.assert_map_points("upper", [
            # 300 extends from the 304B door to the angled 300A doorway.
            (219, 109, "300"), (255, 127, "300"), (370, 93, "300"), (475, 96, "300"),
            (211, 109, "304B"), (255, 137, "304"), (370, 82, "302"),
            (525, 99, "300A"), (481, 119, "300A"),
            # 301 and 302 include their sinks, but not the dividing wall.
            (456, 52, "301"), (449, 52, None), (443, 52, "302"),
            (353, 52, "302"), (347, 52, None), (342, 52, "303"),
            # 304 wraps around the stairwell recesses, not into the little room.
            (301, 268, "304"), (337, 297, "304"), (300, 355, "304"),
            (335, 270, None), (335, 321, None), (331, 351, None), (258, 355, None),
            # 310 includes the angled entry and threshold, not the hall or 311.
            (533, 434, "310"), (522, 447, "310"), (548, 470, "310"),
            (533, 426, None), (550, 434, None), (510, 447, "311"),
            # 314 extends above the old rectangle, but not into the corridor.
            (170, 395, "314"), (95, 401, "314"), (72, 397, None),
        ])

    def test_every_listed_space_has_a_page_and_map_link(self):
        output, _ = self.build()
        overview = Page(output / "spaces/index.html")
        cards = overview.elements("article", "space-card")
        links = overview.elements("a", "map-room")
        self.assertGreater(len(cards), 7)
        self.assertEqual(len(cards), len(links))
        self.assertEqual(len({link["data-room"] for link in links}), len(links))
        for link in links:
            with self.subTest(room=link["data-room"]):
                page = Page(output / link["href"].lstrip("/") / "index.html")
                self.assertIn(link["data-room"], page.text)
                self.assertNotIn("Space " + link["data-room"], " ".join(page.text))
                self.assertEqual(len(page.elements("a", "is-selected")), 1)
                self.assertTrue(any(a.get("href", "").startswith("mailto:hello@nclt.ca")
                                    for a in page.elements("a")))
        self.assertFalse(overview.elements("form"), "No booking form in the directory")

    def test_jewellery_room_is_mapped_as_304b_not_the_304a_it_room(self):
        output, _ = self.build()
        overview = Page(output / "spaces/index.html")
        links = [a for a in overview.elements("a", "map-room")
                 if a["data-room"] == "304B"]
        self.assertEqual(len(links), 1, "Missing jewellery studio map link")
        self.assertEqual(links[0]["href"], "/spaces/304b/")
        detail = Page(output / "spaces/304b/index.html")
        self.assertEqual([a["data-room"] for a in detail.elements("a", "is-selected")], ["304B"])
        self.assertFalse(any(a["data-room"] == "304A"
                             for a in overview.elements("a", "map-room")))
        upper = next(f for f in json.loads((ROOT / "data/floors.json").read_text())
                     if f["id"] == "upper")
        def points(room):
            return [tuple(map(int, point.split(",")))
                    for point in upper["rooms"][room]["points"].split()]

        jewellery = points("304B")
        self.assertLess(max(x for x, _ in jewellery), min(x for x, _ in points("305")))
        self.assertLess(max(y for _, y in jewellery), min(y for _, y in points("304")))

    def test_overview_has_no_building_photo_section(self):
        output, _ = self.build()
        overview = Page(output / "spaces/index.html")
        self.assertFalse(overview.elements("section", "spaces-atmosphere"))
        self.assertFalse(overview.elements("img"))
        self.assertNotIn("Around 606", " ".join(overview.text))
        self.assertNotIn("A place for making.", " ".join(overview.text))

    def test_summary_links_filter_available_spaces_by_rental_type(self):
        output, _ = self.build()
        overview = Page(output / "spaces/index.html")
        links = [a for a in overview.elements("a")
                 if urlsplit(a.get("href", "")).query]
        for term in ("long-term", "short-term"):
            self.assertTrue(any(
                parse_qs(urlsplit(link["href"]).query) ==
                {"status": ["available"], "term": [term]} and
                urlsplit(link["href"]).fragment == "directory"
                for link in links
            ), f"Missing available {term} summary link")

    def test_status_and_term_edits_update_map_card_and_detail(self):
        output, _ = self.build({"name": "Updated studio", "rental_status": "rented",
                                "rental_term": "long-term"})
        overview = Page(output / "spaces/index.html")
        map_link = next(a for a in overview.elements("a", "map-room")
                        if a["data-room"] == "311")
        self.assertIn("is-rented", map_link["class"])
        self.assertIn("is-long-term", map_link["class"])
        self.assertIn("Updated studio", map_link["aria-label"])
        detail = Page(output / "spaces/311/index.html")
        text = " ".join(detail.text)
        self.assertIn("Updated studio", text)
        self.assertIn("Rented", text)
        self.assertIn("Long-term", text)
        self.assertIn("currently rented", text)
        self.assertIn("Edited description for this space.", text)
        self.assertNotIn("preferred dates", text)
        self.assertNotIn("Enquire about this space", text)

    def test_room_size_on_directory_card_and_detail(self):
        for area, expected in [(1234, "1,234 sq ft"), (None, None)]:
            with self.subTest(area=area):
                output, _ = self.build({"area_sq_ft": area})
                overview = (output / "spaces/index.html").read_text()
                card = overview.split('aria-label="Room 311"', 1)[1].split("</article>", 1)[0]
                detail = Page(output / "spaces/311/index.html")
                if expected:
                    self.assertIn(expected, card)
                    self.assertIn("Room size", detail.text)
                    self.assertIn(expected, detail.text)
                else:
                    self.assertNotIn("sq ft", card)
                    self.assertNotIn("Room size", detail.text)

    def test_invalid_room_size_is_rejected(self):
        for area in [0, -10, 1.5, "10 sq ft"]:
            with self.subTest(area=area):
                _, result = self.build({"area_sq_ft": area}, success=False)
                self.assertIn("area_sq_ft must be a positive whole number", result.stdout + result.stderr)

    def test_photo_and_plain_text_fields(self):
        attack = '<img src="x" onerror="alert(1)">'
        output, _ = self.build({
            "name": attack, "features": [attack],
            "photos": [{"image": "images/spaces/textiles.webp", "alt": attack,
                        "caption": "Photo caption", "credit": "Test photographer"}],
        })
        page = Page(output / "spaces/311/index.html")
        images = page.elements("img")
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0]["alt"], attack)
        self.assertNotIn("onerror", images[0])
        self.assertTrue(images[0]["src"].startswith("/images/"))
        self.assertIn("srcset", images[0])
        self.assertTrue((output / images[0]["src"].lstrip("/")).is_file())
        self.assertIn(attack, " ".join(page.text))
        self.assertIn("Test photographer", " ".join(page.text))
        self.assertFalse(page.elements("script"))
        self.assertFalse(page.elements("div", "room-photo-pending"))

    def test_removal_does_not_leave_dead_map_links(self):
        output, _ = self.build(remove="311")
        page = Page(output / "spaces/index.html")
        self.assertFalse(any(a.get("data-room") == "311"
                             for a in page.elements("a", "map-room")))
        self.assertFalse((output / "spaces/311/index.html").exists())

    def test_invalid_status_is_rejected(self):
        _, result = self.build({"rental_status": "maybe"}, success=False)
        self.assertIn("rental_status must be available or rented", result.stdout + result.stderr)

    def test_missing_photo_is_rejected(self):
        _, result = self.build({"photos": [{"image": "missing.jpg", "alt": "A room"}]},
                               success=False)
        self.assertIn("photo must reference an existing image", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
