"""Prepare label-free floor-plan images from the supplied architectural PDF.

One-time asset preparation; NOT needed by Hugo or CI. Requires PyMuPDF:
    python -m pip install pymupdf
    python scripts/prepare_floor_plans.py /path/to/numbered-floor-plans.pdf

Crop coordinates use the 2000px-wide review renders of the 2592 × 1728 PDF.
Only floor-plan linework is exported, not title blocks or historical labels.
Room polygons/labels live separately in data/floors.json and content/spaces/.
"""

from pathlib import Path
import sys

import fitz


ROOT = Path(__file__).resolve().parent.parent
CROPS = {
    "lower": (0, (135, 150, 790, 1095)),
    "main": (0, (1060, 155, 1805, 1105)),
    "upper": (1, (515, 285, 1270, 945)),
}


def main():
    document = fitz.open(sys.argv[1])
    # Remove PDF text without painting over any walls, fixtures or stair lines.
    for page in document:
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    page.add_redact_annot(span["bbox"], fill=False)
        page.apply_redactions(images=0, graphics=0, text=0)
    output = ROOT / "static" / "images" / "floor-plans"
    output.mkdir(parents=True, exist_ok=True)
    scale = 2592 / 2000
    for floor, (page_number, crop) in CROPS.items():
        rectangle = fitz.Rect(*(value * scale for value in crop))
        pixmap = document[page_number].get_pixmap(
            matrix=fitz.Matrix(1.5, 1.5), clip=rectangle, colorspace=fitz.csGRAY,
            alpha=False,
        )
        pixmap.save(output / f"{floor}.png")
        print(f"Prepared {floor}: {pixmap.width} × {pixmap.height}")


if __name__ == "__main__":
    main()
