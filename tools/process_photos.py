#!/usr/bin/env python3
"""Resize/compress photos for the web and strip ALL metadata (EXIF/GPS).
Usage: python3 tools/process_photos.py SRC_DIR [--map map.json]
map.json: {"<source filename>": "descriptive-name.jpg", ...}  (only mapped files are processed)
Output: images/<name>  (max 1600px long side, <300KB, no EXIF, orientation baked in).

Do not crop, blur, patch, or otherwise retouch Kevin's build photos.
Use the original frame; only resize, compress, bake in orientation, and strip metadata.
"""
import sys, os, json
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_PX, MAX_BYTES = 1600, 300_000

def process(src, dst):
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((MAX_PX, MAX_PX), Image.LANCZOS)
        clean = Image.new("RGB", im.size); clean.putdata(list(im.getdata()))  # fresh image: no metadata carried over
        for q in range(85, 40, -5):
            clean.save(dst, "JPEG", quality=q, optimize=True, progressive=True, exif=b"")
            if os.path.getsize(dst) <= MAX_BYTES: break
        s = 1600
        while os.path.getsize(dst) > MAX_BYTES and s > 800:
            s -= 100; c = clean.copy(); c.thumbnail((s, s), Image.LANCZOS)
            c.save(dst, "JPEG", quality=70, optimize=True, progressive=True, exif=b"")
    return os.path.getsize(dst)

if __name__ == "__main__":
    src_dir, mp = sys.argv[1], json.load(open(sys.argv[sys.argv.index("--map") + 1]))
    os.makedirs(os.path.join(ROOT, "images"), exist_ok=True)
    for sname, dname in mp.items():
        n = process(os.path.join(src_dir, sname), os.path.join(ROOT, "images", dname))
        print(f"{dname}: {n//1024} KB")
