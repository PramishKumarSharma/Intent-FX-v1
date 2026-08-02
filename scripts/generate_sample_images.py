"""
Generates a handful of synthetic catalogue-style product photos for local
testing, since real e-commerce product photography can't be redistributed
here (copyright/ToS). Each image is a simple garment silhouette on a
studio-style backdrop -- enough visual separation for background removal
to have real work to do, unlike a photo already on flat white.

Run: python scripts/generate_sample_images.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

SAMPLES_DIR = Path(__file__).parent.parent / "samples"


def _studio_backdrop(size: tuple[int, int], top_color: tuple, bottom_color: tuple) -> Image.Image:
    width, height = size
    backdrop = Image.new("RGB", size)
    draw = ImageDraw.Draw(backdrop)
    for y in range(height):
        t = y / height
        color = tuple(int(top_color[i] + (bottom_color[i] - top_color[i]) * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)
    floor_y = int(height * 0.82)
    draw.line([(0, floor_y), (width, floor_y)], fill=(180, 180, 180), width=2)
    return backdrop


def _shirt(image: Image.Image, fill: tuple, sleeve_fill: tuple) -> None:
    draw = ImageDraw.Draw(image)
    w, h = image.size
    cx, top = w // 2, int(h * 0.2)
    body = [(cx - 90, top + 40), (cx + 90, top + 40), (cx + 80, top + 340), (cx - 80, top + 340)]
    draw.polygon(body, fill=fill)
    draw.polygon([(cx - 90, top + 40), (cx - 150, top + 120), (cx - 100, top + 160), (cx - 70, top + 80)], fill=sleeve_fill)
    draw.polygon([(cx + 90, top + 40), (cx + 150, top + 120), (cx + 100, top + 160), (cx + 70, top + 80)], fill=sleeve_fill)
    draw.polygon([(cx - 40, top), (cx + 40, top), (cx + 25, top + 40), (cx - 25, top + 40)], fill=(240, 240, 240))
    draw.ellipse([cx - 30, top - 10, cx + 30, top + 20], fill=fill)


def _shorts(image: Image.Image, fill: tuple) -> None:
    draw = ImageDraw.Draw(image)
    w, h = image.size
    cx, top = w // 2, int(h * 0.35)
    draw.polygon([(cx - 100, top), (cx + 100, top), (cx + 100, top + 100), (cx + 15, top + 200), (cx, top + 100), (cx - 15, top + 200), (cx - 100, top + 100)], fill=fill)


def _sandals(image: Image.Image, sole_fill: tuple, strap_fill: tuple) -> None:
    draw = ImageDraw.Draw(image)
    w, h = image.size
    cy = int(h * 0.55)
    for dx in (-110, 110):
        draw.ellipse([w // 2 + dx - 60, cy - 20, w // 2 + dx + 60, cy + 140], fill=sole_fill)
        draw.line([(w // 2 + dx - 40, cy + 10), (w // 2 + dx + 40, cy + 10)], fill=strap_fill, width=14)
        draw.line([(w // 2 + dx, cy - 5), (w // 2 + dx, cy + 60)], fill=strap_fill, width=14)


SKUS = [
    {"sku_id": "white_linen_shirt", "kind": "shirt", "fill": (245, 243, 235), "sleeve_fill": (235, 232, 220), "backdrop": ((60, 90, 110), (20, 30, 45))},
    {"sku_id": "denim_jacket", "kind": "shirt", "fill": (60, 90, 140), "sleeve_fill": (50, 78, 122), "backdrop": ((210, 210, 210), (160, 160, 160))},
    {"sku_id": "khaki_shorts", "kind": "shorts", "fill": (196, 178, 128), "backdrop": ((70, 100, 90), (25, 40, 35))},
    {"sku_id": "brown_sandals", "kind": "sandals", "sole_fill": (150, 105, 70), "strap_fill": (90, 60, 40), "backdrop": ((225, 225, 225), (190, 190, 190))},
    {"sku_id": "wool_sweater", "kind": "shirt", "fill": (120, 60, 55), "sleeve_fill": (105, 50, 46), "backdrop": ((80, 70, 90), (35, 30, 45))},
]


def main() -> None:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    size = (600, 800)

    for sku in SKUS:
        image = _studio_backdrop(size, sku["backdrop"][0], sku["backdrop"][1])
        if sku["kind"] == "shirt":
            _shirt(image, sku["fill"], sku["sleeve_fill"])
        elif sku["kind"] == "shorts":
            _shorts(image, sku["fill"])
        elif sku["kind"] == "sandals":
            _sandals(image, sku["sole_fill"], sku["strap_fill"])

        out_path = SAMPLES_DIR / f"{sku['sku_id']}.jpg"
        image.save(out_path, format="JPEG", quality=92)
        print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
