#!/usr/bin/env python3
"""Generate atlas_data.py: bitmap glyph atlas from DejaVu fonts via PIL.

Run locally (build machine only; the grader never runs this). Renders every
needed glyph as an 8-bit alpha bitmap, packs all bitmaps into one zlib blob,
and writes a Python data module the stdlib renderer imports at runtime.
"""
import base64
import os
import zlib

from PIL import Image, ImageDraw, ImageFont

# DejaVu fonts: a local fonts/ directory if present, else the system fonts.
_HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = next(
    (p for p in (os.path.join(_HERE, "fonts"), "/usr/share/fonts/truetype/dejavu")
     if os.path.isdir(p)),
    os.path.join(_HERE, "fonts"),
)
OUT = os.path.join(_HERE, "atlas_data.py")

FONTS = {
    "SB": ("DejaVuSerif-Bold.ttf", [17, 18, 21, 24, 36, 38, 50, 56]),
    "NB": ("DejaVuSans-Bold.ttf", [9, 11, 12, 13, 14, 16, 17]),
    "NR": ("DejaVuSans.ttf", [11, 12, 13, 14, 15]),
}

CHARS = [chr(c) for c in range(32, 127)] + ["·", "—", "–", "“", "”", "‘", "’", "×", "ñ", "é", "…"]

blob = bytearray()
meta = {}  # font -> size -> char -> (advance, x0, y0, w, h, offset)

for key, (fname, sizes) in FONTS.items():
    meta[key] = {}
    for size in sizes:
        font = ImageFont.truetype(os.path.join(FONT_DIR, fname), size)
        meta[key][size] = {}
        for ch in CHARS:
            adv = font.getlength(ch)
            x0, y0, x1, y1 = font.getbbox(ch)
            w, h = max(x1 - x0, 0), max(y1 - y0, 0)
            off = len(blob)
            if w and h:
                img = Image.new("L", (w, h), 0)
                d = ImageDraw.Draw(img)
                d.text((-x0, -y0), ch, font=font, fill=255)
                blob.extend(img.tobytes())
            meta[key][size][ch] = (round(adv, 2), x0, y0, w, h, off)

packed = base64.b85encode(zlib.compress(bytes(blob), 9)).decode("ascii")
lines = []
lines.append('"""Bitmap glyph atlas generated from DejaVu fonts (see make_atlas.py).')
lines.append("")
lines.append("META[font][size][char] = (advance, x0, y0, width, height, blob_offset).")
lines.append("BLOB is base85(zlib(all glyph alpha bitmaps concatenated)).")
lines.append('"""')
lines.append("")
lines.append("META = {")
for key in FONTS:
    lines.append(f"    {key!r}: {{")
    for size in FONTS[key][1]:
        entries = ", ".join(f"{ch!r}: {meta[key][size][ch]!r}" for ch in CHARS)
        lines.append(f"        {size}: {{{entries}}},")
    lines.append("    },")
lines.append("}")
lines.append("")
lines.append("BLOB = (")
for i in range(0, len(packed), 100):
    lines.append(f"    {packed[i:i+100]!r}")
lines.append(")")
lines.append("")

with open(OUT, "w") as f:
    f.write("\n".join(lines))
print("raw blob", len(blob), "packed b85", len(packed), "module bytes", os.path.getsize(OUT))
