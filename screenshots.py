#!/usr/bin/env python3
"""Fetch missing panel pictures from the VCV Library and shrink them. Needs Pillow."""
import io
import json
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
BOX = (440, 520)  # twice the size shown on the page, for sharp screens


def fetch(plugin, slug, path):
    """Save one module's panel picture and return its size."""
    url = f"https://library.vcvrack.com/screenshots/400/{plugin}/{slug}.webp"
    with urllib.request.urlopen(url, timeout=30) as reply:
        picture = Image.open(io.BytesIO(reply.read())).convert("RGBA")
    flat = Image.new("RGB", picture.size, "#808080")
    flat.paste(picture, mask=picture.getchannel("A"))
    flat.thumbnail(BOX, Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    flat.save(path, quality=82, method=6)
    time.sleep(0.2)
    return flat.size


def main():
    data = json.loads((ROOT / "data/modules.json").read_text(encoding="utf-8"))
    for m in data["modules"]:
        path = ROOT / "screenshots" / m["plugin"] / f"{m['slug']}.webp"
        if not path.exists():
            print(path.relative_to(ROOT), fetch(m["plugin"], m["slug"], path))


if __name__ == "__main__":
    main()
