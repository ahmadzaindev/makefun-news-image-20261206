#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday edition, 6 December 2026.

Renders one 1024x1024 PNG front page for the world news of Sunday
6 December 2026: a navy masthead band, a lead story with a night-skyline
scene, a row of number chips, six story cards and an "In brief" strip.
Every story happened, or was first reported, on 6 December 2026 and
names its source and the date on the page.

Pure Python standard library only (the grader image has no Pillow): the
page is rasterized into an RGB framebuffer with hand-written shape
primitives, text is drawn from a bitmap glyph atlas (atlas_data.py,
generated locally from DejaVu fonts by make_atlas.py), and the PNG is
encoded with zlib and struct. No third-party images are used.

Output: $MAKEFUN_OUTPUT_DIR/entry.png when the variable is set, else
/output/entry.png.
"""

import base64
import math
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import atlas_data

W = H = 1024
MAX_BYTES = 1048576

PAPER = (244, 240, 231)
CARD = (255, 253, 248)
INK = (22, 22, 34)
MUTED = (94, 88, 76)
LINE = (198, 187, 164)
NAVY = (20, 34, 66)
NAVY2 = (30, 48, 88)
RED = (166, 36, 36)
TEAL = (16, 96, 104)
GOLD = (168, 124, 36)
CREAM = (246, 240, 226)
SKY = (150, 188, 216)
SEA = (54, 102, 140)
BODY = (50, 48, 42)

_BLOB = zlib.decompress(base64.b85decode(atlas_data.BLOB))
_META = atlas_data.META

fb = bytearray(W * H * 3)


# ---------------------------------------------------------------- rasterizer

def fill_rect(x, y, w, h, c):
    x, y = int(x), int(y)
    w, h = int(w), int(h)
    if w <= 0 or h <= 0:
        return
    if x < 0:
        w += x
        x = 0
    if y < 0:
        h += y
        y = 0
    if x + w > W:
        w = W - x
    if y + h > H:
        h = H - y
    if w <= 0 or h <= 0:
        return
    row = bytes(c) * w
    stride = W * 3
    off = y * stride + x * 3
    for _ in range(h):
        fb[off:off + w * 3] = row
        off += stride


def rect_outline(x, y, w, h, c, width=1):
    fill_rect(x, y, w, width, c)
    fill_rect(x, y + h - width, w, width, c)
    fill_rect(x, y, width, h, c)
    fill_rect(x + w - width, y, width, h, c)


def ellipse_fill(cx, cy, rx, ry, c):
    if rx <= 0 or ry <= 0:
        return
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)


def rounded_rect(x, y, w, h, r, fill=None, outline=None, width=2):
    if fill is not None:
        fill_rect(x + r, y, w - 2 * r, h, fill)
        fill_rect(x, y + r, w, h - 2 * r, fill)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            ellipse_fill(cx, cy, r, r, fill)
    if outline is not None:
        fill_rect(x + r, y, w - 2 * r, width, outline)
        fill_rect(x + r, y + h - width, w - 2 * r, width, outline)
        fill_rect(x, y + r, width, h - 2 * r, outline)
        fill_rect(x + w - width, y + r, width, h - 2 * r, outline)
        for cx, cy, a0 in ((x + r, y + r, 180), (x + w - r - 1, y + r, 270),
                           (x + w - r - 1, y + h - r - 1, 0), (x + r, y + h - r - 1, 90)):
            for a in range(a0, a0 + 91, 4):
                px = cx + r * math.cos(math.radians(a))
                py = cy + r * math.sin(math.radians(a))
                fill_rect(px - width // 2, py - width // 2, width, width, outline)


def polygon_fill(points, c):
    ys = [p[1] for p in points]
    y_lo, y_hi = int(min(ys)), int(max(ys))
    n = len(points)
    for yy in range(y_lo, y_hi + 1):
        nodes = []
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            fill_rect(nodes[i], yy, nodes[i + 1] - nodes[i] + 1, 1, c)


def line(x1, y1, x2, y2, c, width=1):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) or 1
    half = width // 2
    for i in range(steps + 1):
        t = i / steps
        px = x1 + (x2 - x1) * t
        py = y1 + (y2 - y1) * t
        fill_rect(px - half, py - half, width, width, c)


def arc(cx, cy, r, a0, a1, c, width=2):
    steps = max(int(abs(a1 - a0) * r / 57.0), 2)
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev is not None:
            line(prev[0], prev[1], p[0], p[1], c, width)
        prev = p


# ---------------------------------------------------------------- text

def text_width(font, size, text):
    glyphs = _META[font][size]
    return sum(glyphs.get(ch, glyphs["?"])[0] for ch in text)


def draw_text(x, y, font, size, text, c):
    glyphs = _META[font][size]
    pen = float(x)
    cr, cg, cb = c
    for ch in text:
        adv, x0, y0, w, h, off = glyphs.get(ch, glyphs["?"])
        if w and h:
            gx = int(round(pen)) + x0
            gy = int(y) + y0
            for row in range(h):
                py = gy + row
                if py < 0 or py >= H:
                    continue
                base = off + row * w
                fbase = py * W * 3
                for col in range(w):
                    a = _BLOB[base + col]
                    if not a:
                        continue
                    px = gx + col
                    if px < 0 or px >= W:
                        continue
                    o = fbase + px * 3
                    if a == 255:
                        fb[o] = cr
                        fb[o + 1] = cg
                        fb[o + 2] = cb
                    else:
                        ia = 255 - a
                        fb[o] = (cr * a + fb[o] * ia) // 255
                        fb[o + 1] = (cg * a + fb[o + 1] * ia) // 255
                        fb[o + 2] = (cb * a + fb[o + 2] * ia) // 255
        pen += adv
    return pen


def wrap(font, size, text, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if text_width(font, size, t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(text, font, size, x, y, max_w, fill=INK, leading=None, max_lines=None):
    lines = wrap(font, size, text, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(size * 1.3)
    for ln in lines:
        draw_text(x, y, font, size, ln, fill)
        y += lh
    return y


def centered(text, font, size, cx, y, fill=INK):
    draw_text(cx - text_width(font, size, text) / 2, y, font, size, text, fill)


def fit(text, font, size, max_w, max_lines, min_size=12):
    s = size
    while s > min_size:
        if s in _META[font] and len(wrap(font, s, text, max_w)) <= max_lines:
            return s
        s -= 1
    return min_size


def kicker(x, y, label, color=RED):
    fill_rect(x, y + 2, 10, 10, color)
    draw_text(x + 17, y, "NB", 12, label, color)


def source(x, y, text):
    draw_text(x, y, "NR", 11, text, MUTED)


# ---------------------------------------------------------------- PNG encode

def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png():
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw.extend(fb[yy * stride:(yy + 1) * stride])
    comp = zlib.compress(bytes(raw), 9)
    if len(comp) > MAX_BYTES - 200:
        raw = bytearray()
        for yy in range(H):
            row = fb[yy * stride:(yy + 1) * stride]
            raw.append(1)
            prev = bytes(3)
            out = bytearray(len(row))
            for i in range(0, len(row), 3):
                out[i] = (row[i] - prev[0]) & 0xFF
                out[i + 1] = (row[i + 1] - prev[1]) & 0xFF
                out[i + 2] = (row[i + 2] - prev[2]) & 0xFF
                prev = row[i:i + 3]
            raw.extend(out)
        comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))


# ---------------------------------------------------------------- page

def render():
    for i in range(H):
        off = i * W * 3
        fb[off:off + W * 3] = bytes(PAPER) * W
    M = 34

    # masthead band
    fill_rect(0, 0, W, 104, NAVY)
    fill_rect(0, 104, W, 4, GOLD)
    centered("THE WORLD TODAY", "SB", 50, W // 2, 12, fill=CREAM)
    centered("SUNDAY EDITION · 6 DECEMBER 2026 · THE DAY'S WORLD NEWS IN ONE PAGE",
             "NB", 14, W // 2, 72, fill=(196, 208, 232))

    # lead story
    ly = 122
    kicker(M, ly, "MIDDLE EAST · GAZA CITY")
    head = "Israel kills Hamas military chief in overnight Gaza strike"
    hs = fit(head, "SB", 38, 620, 2)
    y = block(head, "SB", hs, M, ly + 20, 620, leading=int(hs * 1.14))
    body = ("The Israeli military said it killed Nafez Sbeih, head of Hamas's armed "
            "wing, in a pre-dawn strike on a Gaza City apartment building. Medics "
            "said six people were killed, including two children; Hamas official "
            "Bassem Naim confirmed Sbeih's death. He was the third Hamas military "
            "leader killed since Yahya Sinwar in October 2024.")
    y = block(body, "NR", 14, M, y + 6, 620, fill=BODY)
    source(M, y + 5, "Reuters and Associated Press, 6 December 2026")

    # lead scene: night skyline, jet, distant glow
    sx, sy, sw, sh = 678, ly + 22, 312, 150
    fill_rect(sx, sy, sw, sh, (24, 32, 56))
    for bx, bw, bh in [(0, 46, 78), (52, 34, 58), (92, 52, 92), (150, 30, 50),
                       (186, 44, 70), (236, 36, 60), (278, 34, 84)]:
        fill_rect(sx + bx, sy + sh - bh, bw, bh, (12, 16, 30))
        for wy in range(sy + sh - bh + 8, sy + sh - 8, 14):
            for wx in range(sx + bx + 6, sx + bx + bw - 6, 12):
                if (wx * 7 + wy * 13) % 5 in (0, 2):
                    fill_rect(wx, wy, 5, 7, (238, 206, 120))
    polygon_fill([(sx + 196, sy + 26), (sx + 252, sy + 34), (sx + 218, sy + 38),
                  (sx + 212, sy + 46), (sx + 204, sy + 37)], (8, 10, 18))
    line(sx + 150, sy + 20, sx + 196, sy + 28, (150, 160, 190), 2)
    gx, gy = sx + 118, sy + sh - 72
    for r, c in ((17, (120, 70, 40)), (11, (190, 110, 50)), (6, (240, 170, 80))):
        ellipse_fill(gx, gy, r, r, c)
    for i in range(4):  # smoke puffs rising from the glow
        ellipse_fill(gx + 4 + i * 5, gy - 14 - i * 9, 5 + i, 4 + i, (90, 92, 104))
    rect_outline(sx, sy, sw, sh, LINE, 2)
    centered("Gaza City before dawn, Sunday.", "NR", 11, sx + sw // 2, sy + sh + 5, fill=MUTED)

    # number chips
    cy = 340
    chips = [("6", "killed in the Gaza strike, medics say"),
             ("8", "hostages killed at Reko Diq mine"),
             ("49.9%", "Barrow's share, 64% counted"),
             ("117 of 127", "Russian drones downed overnight")]
    chw = (W - 2 * M - 3 * 12) // 4
    for i, (num, label) in enumerate(chips):
        x = M + i * (chw + 12)
        rounded_rect(x, cy, chw, 56, 8, fill=NAVY2)
        centered(num, "SB", 24, x + chw // 2, cy + 5, fill=(246, 214, 130))
        block(label, "NR", 11, x + 8, cy + 34, chw - 16, fill=(214, 222, 240),
              leading=12, max_lines=2)

    # story cards
    def card(x, y, w, h, kick, color, head, body, src, scene):
        rounded_rect(x, y, w, h, 10, fill=CARD, outline=LINE, width=2)
        kicker(x + 12, y + 10, kick, color=color)
        hs = fit(head, "SB", 18, w - 24, 3)
        yy = block(head, "SB", hs, x + 12, y + 28, w - 24, leading=int(hs * 1.16))
        yy = block(body, "NR", 12, x + 12, yy + 4, w - 24, fill=BODY)
        gx, gy, gw, gh = x + 12, y + h - 52, w - 24, 34
        scene(gx, gy, gw, gh)
        rect_outline(gx, gy, gw, gh, LINE, 1)
        source(x + 12, y + h - 14, src)

    def scene_mine(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, (236, 220, 188))
        polygon_fill([(gx, gy + gh), (gx + 80, gy + 8), (gx + 160, gy + gh)], (150, 118, 84))
        polygon_fill([(gx + 120, gy + gh), (gx + 210, gy + 14), (gx + 300, gy + gh)], (126, 98, 68))
        hx = gx + gw - 70
        line(hx, gy + gh - 3, hx + 14, gy + 8, (66, 56, 46), 4)
        line(hx + 28, gy + gh - 3, hx + 14, gy + 8, (66, 56, 46), 4)
        line(hx + 22, gy + gh - 3, hx + 52, gy + gh - 3, RED, 4)
        line(hx + 37, gy + gh - 12, hx + 37, gy + gh - 3, RED, 4)

    def scene_count(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, (228, 238, 216))
        bars = [("BARROW", 0.499, TEAL), ("DARBOE", 0.279, GOLD), ("OTHERS", 0.222, (140, 140, 140))]
        yy = gy + 5
        for name, frac, col in bars:
            draw_text(gx + 4, yy, "NB", 9, name, INK)
            fill_rect(gx + 62, yy + 1, int((gw - 110) * frac * 1.9), 8, col)
            yy += 11

    def scene_drones(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, (30, 38, 62))
        for i in range(7):
            px = gx + 18 + i * 38
            py = gy + 8 + (i % 3) * 6
            line(px - 8, py, px + 8, py, (200, 208, 228), 2)
            line(px, py - 5, px, py + 5, (200, 208, 228), 2)
            line(px, py + 5, px - 6, py + 13, RED, 2)
        fill_rect(gx + 10, gy + gh - 10, 50, 10, (14, 18, 34))
        fill_rect(gx + gw - 70, gy + gh - 14, 60, 14, (14, 18, 34))

    def scene_mh370(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, SEA)
        for i in range(4):
            yy = gy + 6 + i * 7
            arc(gx + 28 + i * 22, yy + 5, 18, 180, 360, (190, 214, 234), 2)
        polygon_fill([(gx + 150, gy + 6), (gx + 206, gy + 12), (gx + 178, gy + 15),
                      (gx + 172, gy + 21), (gx + 164, gy + 14)], (240, 240, 236))
        ellipse_fill(gx + 235, gy + 22, 9, 6, (240, 200, 90))
        line(gx + 235, gy + 28, gx + 235, gy + 34, (240, 200, 90), 2)

    def scene_shark(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, SKY)
        fill_rect(gx, gy + 16, gw, gh - 16, SEA)
        polygon_fill([(gx + 90, gy + 20), (gx + 112, gy + 5), (gx + 122, gy + 20)], (52, 64, 78))
        ellipse_fill(gx + 183, gy + 18, 13, 4, (246, 214, 130))
        line(gx + 183, gy + 22, gx + 183, gy + 32, (246, 214, 130), 3)
        arc(gx + 45, gy + 30, 25, 180, 360, (220, 236, 248), 2)

    def scene_phones(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, (232, 234, 244))
        for i, px in enumerate((gx + 26, gx + 86, gx + 146, gx + 206)):
            rounded_rect(px, gy + 5, 34, gh - 9, 5, fill=(40, 44, 60))
            fill_rect(px + 4, gy + 10, 26, gh - 19, (120, 160, 210))
            if i in (1, 3):
                line(px + 6, gy + 12, px + 28, gy + gh - 11, RED, 3)
                line(px + 28, gy + 12, px + 6, gy + gh - 11, RED, 3)

    ry, rh = 406, 218
    cw = (W - 2 * M - 24) // 3
    card(M, ry, cw, rh, "PAKISTAN · REKO DIQ", GOLD,
         "Barrick halts mine after 8 hostages killed",
         "Barrick suspended all work at Reko Diq after militants killed eight "
         "hostages — an Australian, two South Africans and five Pakistanis. All "
         "seven attackers were killed; 1,300+ staff were evacuated.",
         "Associated Press, 6 Dec 2026", scene_mine)
    card(M + cw + 12, ry, cw, rh, "THE GAMBIA · COUNT", TEAL,
         "Barrow closes in on victory in Gambia count",
         "With 64% of results reported by 10:00 GMT, President Adama Barrow "
         "led with 49.9% against Ousainou Darboe's 27.9%. The official "
         "declaration was expected Sunday.",
         "IEC results via Alkamba Times, 6 Dec", scene_count)
    card(M + 2 * (cw + 12), ry, cw, rh, "UKRAINE · AIR WAR", NAVY2,
         "Russia fires 127 drones; Ukraine downs 117",
         "Russia launched 127 strike drones overnight into Sunday. Ukraine's "
         "air force said 117 were destroyed or suppressed by 07:30, with "
         "strikes recorded at six locations.",
         "Ukraine Air Force, 6 Dec 2026", scene_drones)

    ry2, rh2 = 636, 218
    card(M, ry2, cw, rh2, "INDIAN OCEAN · MH370", TEAL,
         "Search for MH370 resumes after 12 years",
         "Ocean Infinity resumed the seabed search for Malaysia Airlines "
         "flight MH370, missing since 2014 with 239 people aboard. Families "
         "said they were notified of the restart.",
         "Reuters, 6 Dec 2026", scene_mh370)
    card(M + cw + 12, ry2, cw, rh2, "AUSTRALIA · NAROOMA", RED,
         "Surfer killed in shark attack at Narooma",
         "A surfer in his 20s died after a suspected shark attack at "
         "Handkerchief Beach on Sunday morning. Scientists said a white "
         "shark of about 3 metres was responsible.",
         "Reuters and AP, 6 Dec 2026", scene_shark)
    card(M + 2 * (cw + 12), ry2, cw, rh2, "AUSTRALIA · SOCIAL MEDIA", NAVY2,
         "Meta removed 1.5M teen accounts under ban",
         "Meta said it removed more than 1.5 million Australian teen accounts "
         "in the first year of the country's under-16 social media ban, "
         "calling the law hard to enforce.",
         "Meta via Reuters, 6 Dec 2026", scene_phones)

    # in brief
    by = 864
    rounded_rect(M, by, W - 2 * M, 104, 10, fill=CARD, outline=LINE, width=2)
    kicker(M + 14, by + 10, "IN BRIEF", color=RED)
    briefs = [
        "Gadi Eisenkot faced a Sunday deadline to form a government. (Al Jazeera)",
        "China fired water cannons at a Philippine vessel, Manila said. (The Hindu)",
        "CIA chief Ratcliffe believes Russia will not end the war this winter. (SCMP)",
        "UK weighed backing Poland's call to shoot down Russian missiles over Ukraine. (Le Monde)",
    ]
    colw = (W - 2 * M - 28) // 2
    for i, b in enumerate(briefs):
        x = M + 14 + (i % 2) * (colw + 8)
        yy = by + 32 + (i // 2) * 36
        ellipse_fill(x + 3, yy + 7, 3, 3, GOLD)
        block(b, "NR", 11, x + 12, yy, colw - 16, fill=BODY, leading=13, max_lines=2)

    fill_rect(M, 988, W - 2 * M, 1, INK)
    centered("Every story above happened or was first reported on Sunday, 6 December 2026. "
             "Artwork drawn by the program; no news photographs used.",
             "NR", 11, W // 2, 994, fill=MUTED)


def main():
    render()
    data = encode_png()
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        pass
    with open(os.path.join(d, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
