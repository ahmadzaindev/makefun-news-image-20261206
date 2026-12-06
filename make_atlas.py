#!/usr/bin/env python3
"""Generate atlas_data.py: bitmap glyph atlas from DejaVu fonts via PIL.

Run locally (build machine only; the grader never runs this). Renders every
needed glyph as an 8-bit alpha bitmap, packs the bitmaps per (font, size)
as base85(zlib(segment)) in long lines, and writes a Python data module
the stdlib renderer imports at runtime. The generated module rebuilds the
single concatenated blob at import time, so META offsets and the META/BLOB
API seen by main.py are unchanged.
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
segments = []  # (font, size, start, end) slices of blob, in build order

for key, (fname, sizes) in FONTS.items():
    meta[key] = {}
    for size in sizes:
        font = ImageFont.truetype(os.path.join(FONT_DIR, fname), size)
        meta[key][size] = {}
        seg_start = len(blob)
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
        segments.append((key, size, seg_start, len(blob)))

# Pack each (font, size) segment on its own: base85(zlib(segment)), split
# into long lines. atlas_data.py concatenates the decoded segments in build
# order, which reproduces the original blob byte for byte, so the META
# offsets stay valid and the public META/BLOB API is unchanged.
CHUNK = 2000
packed_parts = {}
total_packed = 0
for key, size, start, end in segments:
    seg = base64.b85encode(zlib.compress(bytes(blob[start:end]), 9)).decode("ascii")
    packed_parts[(key, size)] = seg
    total_packed += len(seg)

lines = []
lines.append('"""Bitmap glyph atlas generated from DejaVu fonts (see make_atlas.py).')
lines.append("")
lines.append("META[font][size][char] = (advance, x0, y0, width, height, blob_offset).")
lines.append("Glyph bitmaps are stored packed per (font, size) in _PARTS as")
lines.append("base85(zlib(segment)); BLOB below rebuilds base85(zlib(all bitmaps")
lines.append("concatenated in build order)), exactly what the renderer expects.")
lines.append('"""')
lines.append("")
lines.append("import base64 as _b64")
lines.append("import zlib as _zlib")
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
lines.append("_PARTS = {")
for key in FONTS:
    lines.append(f"    {key!r}: {{")
    for size in FONTS[key][1]:
        seg = packed_parts[(key, size)]
        chunks = " ".join(repr(seg[i:i + CHUNK]) for i in range(0, len(seg), CHUNK))
        lines.append(f"        {size}: ({chunks}),")
    lines.append("    },")
lines.append("}")
lines.append("")
order = [(key, size) for key, size, _, _ in segments]
lines.append(f"_ORDER = {order!r}")
lines.append("")
lines.append("_raw = b''.join(")
lines.append("    _zlib.decompress(_b64.b85decode(''.join(_PARTS[k][s])))")
lines.append("    for k, s in _ORDER")
lines.append(")")
lines.append("BLOB = _b64.b85encode(_zlib.compress(_raw, 9)).decode('ascii')")
lines.append("del _raw")
lines.append("")

# Self-check: the packed segments must rebuild the exact original blob,
# otherwise META offsets would silently point at the wrong glyphs.
rebuilt = b"".join(
    zlib.decompress(base64.b85decode(packed_parts[(key, size)]))
    for key, size, _, _ in segments
)
assert rebuilt == bytes(blob), "packed segments do not rebuild the blob"
assert base64.b85encode(zlib.compress(rebuilt, 9)).decode("ascii") == \
    base64.b85encode(zlib.compress(bytes(blob), 9)).decode("ascii")

with open(OUT, "w") as f:
    f.write("\n".join(lines))
print("raw blob", len(blob), "packed b85 (per font/size)", total_packed,
      "module bytes", os.path.getsize(OUT), "module lines", len(lines))
