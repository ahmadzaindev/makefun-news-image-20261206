#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday edition, 6 December 2026.

Renders one 1024x1024 PNG front page for the world news of Sunday
6 December 2026: a navy masthead band, a full-width lead story with a
night-skyline banner scene, a row of number chips, six story cards and
an "In brief" strip. Every story happened, or was first reported, on
6 December 2026 and names its source and the date on the page.

All artwork is drawn with PIL shapes in this file; no third-party images.
Bundled DejaVu fonts (fonts/) keep the render identical offline. If PIL
is missing at runtime the program copies the bundled entry.png rendered
by this same code. Output: /output/entry.png (or $MAKEFUN_OUTPUT_DIR,
or ./entry.png when /output does not exist).
"""

import math
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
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


def out_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not d:
        d = "/output" if os.path.isdir("/output") else "."
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "entry.png")


def main():
    dest = out_path()
    try:
        img = render()
    except Exception:
        shutil.copyfile(os.path.join(HERE, "entry.png"), dest)
        return
    img.save(dest, format="PNG", optimize=True)
    if os.path.getsize(dest) > MAX_BYTES:
        img.convert("RGB").save(dest, format="JPEG", quality=86)


def render():
    from PIL import Image, ImageDraw, ImageFont

    def F(name, size):
        for base in (os.path.join(HERE, "fonts"), HERE,
                     "/usr/share/fonts/truetype/dejavu"):
            p = os.path.join(base, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    SB, SR = "DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf"
    NB, NR = "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    def wrap(text, font, max_w):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def block(text, font, x, y, max_w, fill=INK, leading=None, max_lines=None):
        lines = wrap(text, font, max_w)
        if max_lines:
            lines = lines[:max_lines]
        lh = leading or int(font.size * 1.3)
        for ln in lines:
            d.text((x, y), ln, font=font, fill=fill)
            y += lh
        return y

    def centered(text, font, cx, y, fill=INK):
        d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)

    def fit(text, name, size, max_w, max_lines, min_size=12):
        s = size
        while s > min_size:
            f = F(name, s)
            if len(wrap(text, f, max_w)) <= max_lines:
                return f
            s -= 1
        return F(name, min_size)

    def kicker(x, y, label, color=RED):
        d.rectangle([x, y + 2, x + 10, y + 12], fill=color)
        d.text((x + 17, y), label, font=F(NB, 12), fill=color)

    def source(x, y, text):
        d.text((x, y), text, font=F(NR, 11), fill=MUTED)

    M = 34

    # ---------------------------------------------------------- masthead band
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.rectangle([0, 104, W, 108], fill=GOLD)
    centered("THE WORLD TODAY", F(SB, 50), W // 2, 12, fill=CREAM)
    centered("SUNDAY EDITION · 6 DECEMBER 2026 · THE DAY'S WORLD NEWS IN ONE PAGE",
             F(NB, 14), W // 2, 72, fill=(196, 208, 232))

    # ---------------------------------------------------------- lead story
    ly = 122
    kicker(M, ly, "MIDDLE EAST · GAZA CITY")
    head = "Israel kills Hamas military chief in overnight Gaza strike"
    hf = fit(head, SB, 38, 620, 2)
    y = block(head, hf, M, ly + 20, 620, leading=int(hf.size * 1.14))
    body = ("The Israeli military said it killed Nafez Sbeih, head of Hamas's armed "
            "wing, in a pre-dawn strike on a Gaza City apartment building. Medics "
            "said six people were killed, including two children; Hamas official "
            "Bassem Naim confirmed Sbeih's death. He was the third Hamas military "
            "leader killed since Yahya Sinwar in October 2024.")
    y = block(body, F(NR, 14), M, y + 6, 620, fill=(50, 48, 42))
    source(M, y + 5, "Reuters and Associated Press, 6 December 2026")

    # lead banner scene: night skyline, jet, distant glow (right of text)
    sx, sy, sw, sh = 678, ly + 22, 312, 150
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=(24, 32, 56))
    for i, (bx, bw, bh) in enumerate([(0, 46, 78), (52, 34, 58), (92, 52, 92),
                                      (150, 30, 50), (186, 44, 70), (236, 36, 60),
                                      (278, 34, 84)]):
        d.rectangle([sx + bx, sy + sh - bh, sx + bx + bw, sy + sh], fill=(12, 16, 30))
        for wy in range(sy + sh - bh + 8, sy + sh - 8, 14):
            for wx in range(sx + bx + 6, sx + bx + bw - 6, 12):
                if (wx * 7 + wy * 13) % 5 in (0, 2):
                    d.rectangle([wx, wy, wx + 5, wy + 7], fill=(238, 206, 120))
    # jet silhouette + trail
    d.polygon([(sx + 196, sy + 26), (sx + 252, sy + 34), (sx + 218, sy + 38),
               (sx + 212, sy + 46), (sx + 204, sy + 37)], fill=(8, 10, 18))
    d.line([sx + 150, sy + 20, sx + 196, sy + 28], fill=(150, 160, 190), width=2)
    # distant glow over one block
    gx, gy = sx + 118, sy + sh - 96
    for r, c in ((26, (120, 70, 40)), (18, (190, 110, 50)), (11, (240, 170, 80))):
        d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=c)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=LINE, width=2)
    centered("Gaza City before dawn, Sunday.", F(NR, 11), sx + sw // 2, sy + sh + 5, fill=MUTED)

    # ---------------------------------------------------------- number chips
    cy = 340
    chips = [("6", "killed in the Gaza strike, medics say"),
             ("8", "hostages killed at Reko Diq mine"),
             ("49.9%", "Barrow's share, 64% counted"),
             ("117 of 127", "Russian drones downed overnight")]
    chw = (W - 2 * M - 3 * 12) // 4
    for i, (num, label) in enumerate(chips):
        x = M + i * (chw + 12)
        d.rounded_rectangle([x, cy, x + chw, cy + 56], radius=8, fill=NAVY2)
        centered(num, F(SB, 24), x + chw // 2, cy + 5, fill=(246, 214, 130))
        block(label, F(NR, 11), x + 8, cy + 34, chw - 16, fill=(214, 222, 240),
              leading=12, max_lines=2)

    # ---------------------------------------------------------- story cards
    def card(x, y, w, h, kick, color, head, body, src, scene):
        d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD, outline=LINE, width=2)
        kicker(x + 12, y + 10, kick, color=color)
        hf = fit(head, SB, 18, w - 24, 3)
        yy = block(head, hf, x + 12, y + 28, w - 24, leading=int(hf.size * 1.16))
        yy = block(body, F(NR, 12), x + 12, yy + 4, w - 24, fill=(50, 48, 42))
        gx, gy, gw, gh = x + 12, y + h - 58, w - 24, 40
        scene(gx, gy, gw, gh)
        d.rectangle([gx, gy, gx + gw, gy + gh], outline=LINE, width=1)
        source(x + 12, y + h - 14, src)

    def scene_mine(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=(236, 220, 188))
        d.polygon([(gx, gy + gh), (gx + 80, gy + 8), (gx + 160, gy + gh)], fill=(150, 118, 84))
        d.polygon([(gx + 120, gy + gh), (gx + 210, gy + 14), (gx + 300, gy + gh)], fill=(126, 98, 68))
        hx = gx + gw - 70
        d.line([hx, gy + gh - 3, hx + 14, gy + 8], fill=(66, 56, 46), width=4)
        d.line([hx + 28, gy + gh - 3, hx + 14, gy + 8], fill=(66, 56, 46), width=4)
        d.line([hx + 22, gy + gh - 3, hx + 52, gy + gh - 3], fill=RED, width=4)
        d.line([hx + 37, gy + gh - 12, hx + 37, gy + gh - 3], fill=RED, width=4)

    def scene_count(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=(228, 238, 216))
        bars = [("BARROW", 0.499, TEAL), ("DARBOE", 0.279, GOLD), ("OTHERS", 0.222, (140, 140, 140))]
        yy = gy + 5
        for name, frac, col in bars:
            d.text((gx + 4, yy), name, font=F(NB, 9), fill=INK)
            d.rectangle([gx + 62, yy + 1, gx + 62 + int((gw - 110) * frac * 1.9), yy + 9], fill=col)
            yy += 13

    def scene_drones(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=(30, 38, 62))
        for i in range(7):
            px = gx + 18 + i * 38
            py = gy + 8 + (i % 3) * 7
            d.line([px - 8, py, px + 8, py], fill=(200, 208, 228), width=2)
            d.line([px, py - 5, px, py + 5], fill=(200, 208, 228), width=2)
            d.line([px, py + 5, px - 6, py + 14], fill=RED, width=2)
        d.rectangle([gx + 10, gy + gh - 10, gx + 60, gy + gh], fill=(14, 18, 34))
        d.rectangle([gx + gw - 70, gy + gh - 14, gx + gw - 10, gy + gh], fill=(14, 18, 34))

    def scene_mh370(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=SEA)
        for i in range(5):
            yy = gy + 8 + i * 7
            d.arc([gx + 10 + i * 22, yy, gx + 46 + i * 22, yy + 10], start=0, end=180,
                  fill=(190, 214, 234), width=2)
        d.polygon([(gx + 150, gy + 6), (gx + 206, gy + 12), (gx + 178, gy + 15),
                   (gx + 172, gy + 21), (gx + 164, gy + 14)], fill=(240, 240, 236))
        d.ellipse([gx + 226, gy + 16, gx + 244, gy + 28], fill=(240, 200, 90))
        d.line([gx + 235, gy + 28, gx + 235, gy + 36], fill=(240, 200, 90), width=2)

    def scene_shark(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=SKY)
        d.rectangle([gx, gy + 18, gx + gw, gy + gh], fill=SEA)
        d.polygon([(gx + 90, gy + 22), (gx + 112, gy + 6), (gx + 122, gy + 22)], fill=(52, 64, 78))
        d.ellipse([gx + 170, gy + 16, gx + 196, gy + 24], fill=(246, 214, 130))
        d.line([gx + 183, gy + 24, gx + 183, gy + 34], fill=(246, 214, 130), width=3)
        d.arc([gx + 20, gy + 24, gx + 70, gy + 36], start=0, end=180, fill=(220, 236, 248), width=2)

    def scene_phones(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=(232, 234, 244))
        for i, px in enumerate((gx + 26, gx + 86, gx + 146, gx + 206)):
            d.rounded_rectangle([px, gy + 6, px + 34, gy + gh - 4], radius=5,
                                fill=(40, 44, 60), outline=(20, 22, 32))
            d.rectangle([px + 4, gy + 11, px + 30, gy + gh - 10], fill=(120, 160, 210))
            if i in (1, 3):
                d.line([px + 6, gy + 13, px + 28, gy + gh - 12], fill=RED, width=3)
                d.line([px + 28, gy + 13, px + 6, gy + gh - 12], fill=RED, width=3)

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

    # ---------------------------------------------------------- in brief
    by = 864
    d.rounded_rectangle([M, by, W - M, by + 104], radius=10, fill=CARD, outline=LINE, width=2)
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
        d.ellipse([x, yy + 4, x + 6, yy + 10], fill=GOLD)
        block(b, F(NR, 11), x + 12, yy, colw - 16, fill=(50, 48, 42), leading=13, max_lines=2)

    d.line([M, 988, W - M, 988], fill=INK, width=1)
    centered("Every story above happened or was first reported on Sunday, 6 December 2026. "
             "Artwork drawn by the program; no news photographs used.",
             F(NR, 11), W // 2, 994, fill=MUTED)
    return img


if __name__ == "__main__":
    main()
