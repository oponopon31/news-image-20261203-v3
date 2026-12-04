r"""generate.py -- build the news image for make.fun news-image-20261203.

An open magazine on a mauve surface, carrying all 40 world-news stories of
Thursday 3 December 2026. Run locally; writes a 1024x1024 PNG under 1 MiB.

    python3 generate.py [output.png]

Default output is entry.png next to this file. Deterministic: only a seeded
RNG is used, no timestamps, so two runs produce identical bytes.

Fonts (local render only, never committed):
    Georgia Bold -> C:\Windows\Fonts\georgiab.ttf
    Arial Bold   -> C:\Windows\Fonts\arialbd.ttf
with the local fallbacks listed below. If no candidate exists the script
stops with a clear error message.
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

GEORGIA_CANDIDATES = [
    r"C:\Windows\Fonts\georgiab.ttf",
    os.path.expanduser(
        "~/workspace/makefun/news-image-20261203-v2-work/fonts/Georgia-Bold.ttf"
    ),
]
ARIAL_CANDIDATES = [
    r"C:\Windows\Fonts\arialbd.ttf",
    os.path.expanduser(
        "~/workspace/makefun/news-image-20261203-v2-work/fonts/Arial-Bold.ttf"
    ),
]


def find_font(candidates, label):
    for path in candidates:
        if os.path.isfile(path):
            return path
    sys.exit("ERROR: %s font not found; tried: %s" % (label, ", ".join(candidates)))


GEORGIA = find_font(GEORGIA_CANDIDATES, "Georgia Bold")
ARIAL = find_font(ARIAL_CANDIDATES, "Arial Bold")

# ---------------------------------------------------------------- palette
MAUVE = (213, 194, 195)           # #D5C2C3
DARK = (58, 58, 60)               # #3A3A3C
YELLOW = (247, 181, 0)            # #F7B500
RED = (192, 57, 43)               # #C0392B
SEPARATOR = (90, 90, 94)          # #5A5A5E
PAGE_EDGE = (244, 242, 238)       # #F4F2EE
PAGE_EDGE_LINE = (207, 203, 196)  # #CFCBC4
WHITE = (255, 255, 255)
INK = (17, 17, 17)                # #111
GREY_MID = (107, 107, 110)        # #6B6B6E
GREY_DARK = (62, 62, 64)          # #3E3E40

PAGE_W, PAGE_H = 1000, 1300
SMALL_W, SMALL_H = 640, 832
CANVAS = 1024

# quads are (TL, TR, BR, BL) on the 1024 canvas
LEFT_QUAD = [(24, 200), (510, 186), (510, 842), (24, 834)]
RIGHT_QUAD = [(510, 186), (1000, 206), (1000, 826), (510, 842)]
BOOK_OUTLINE = [(24, 200), (510, 186), (1000, 206),
                (1000, 826), (510, 842), (24, 834)]

HEADLINES = [
    "Russia pounds Ukraine, 19 killed",
    "Missile debris rains on Riyadh tower",
    "Kim ends first state visit to China",
    "NATO split on Ukraine intercepts",
    "UAE quits Sudan peace Quad",
    "Oil climbs a third day on Gulf attacks",
    "Dollar hits a 21-month high",
    "Bitcoin slips below $60,000",
    "Nvidia chief faces Senate on chips",
    "Papua riot toll rises to 10",
    "Europa Clipper swings past Earth",
    "Seoul admits martial-law failures",
    "ISS crew tests muscle, cancer drugs",
    "Egypt sets terms for Israel's next govt",
    "China drops denuclearisation talk on N. Korea",
    "Two more tankers hit mines near Hormuz",
    "Trump pardons boxer Joe Louis, posthumously",
    "Burnham defends UK-EU deal in Commons",
    "Bennett blocks Eisenkot's minority govt path",
    "US commits $126M to Philippine projects",
    "Indonesia targets 6% growth in 2027",
    "Rajya Sabha to vote on delimitation bills",
    "World leaders arrive in Bali for New Asia Forum",
    "Delta to launch Singapore-Seattle flights in 2027",
    "SPM leak culprits must face court, says Zahid",
    "MP warns against Papua and Kendari hoaxes",
    "South Korea tightens crypto transfer reporting",
    "Fonterra posts strong first-quarter profit",
    "China services growth quickens; jobs fall",
    "Japan services growth slows to six-month low",
    "Gold and silver rebound on 3 December",
    "Crypto market cap falls 3.5% to $2.06 trillion",
    "Tesla shareholders vote on Musk's $158bn pay",
    "Clearing ageing cells cuts blood pressure in mice",
    "Norway ousts Nobel Peace Prize chair",
    "Trump clears Syria for US military aid",
    "Denmark joins France nuclear deterrence pact",
    "UK bans hospitals paying hacker ransoms",
    "China plans rules for human-robot relationships",
    "Tech giants urge urgent encryption upgrade",
]


# ---------------------------------------------------------------- text tools
def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines (never clipped)."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def leading(font):
    return int(round(font.size * 1.15))


def block_height(font, n_lines):
    asc, desc = font.getmetrics()
    return (n_lines - 1) * leading(font) + asc + desc


def fit_lines(draw, text, size0, size_min, max_width, max_lines, max_height=None):
    """Shrink 1px at a time until the text fits in max_lines (and height)."""
    size = size0
    while True:
        font = ImageFont.truetype(ARIAL, size)
        lines = wrap_text(draw, text, font, max_width)
        ok = len(lines) <= max_lines
        if ok and max_height is not None:
            ok = block_height(font, len(lines)) <= max_height
        if ok or size <= size_min:
            return font, lines
        size -= 1


def fit_width(draw, text, font_path, max_width, max_size):
    """Largest size up to max_size whose text fits max_width."""
    size = max_size
    while size > 1:
        font = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 1
    return ImageFont.truetype(font_path, 1)


# ---------------------------------------------------------------- geometry
def perspective_coeffs(quad, src_w, src_h):
    """Coefficients mapping canvas coords back to source coords.

    PIL's PERSPECTIVE transform wants, for an output pixel (x, y), the
    source pixel (u, v) with u = (a x + b y + c) / (g x + h y + 1) and
    v = (d x + e y + f) / (g x + h y + 1). Solve for a..h from the four
    corner correspondences (quad TL,TR,BR,BL <-> source corners).
    """
    src = [(0, 0), (src_w, 0), (src_w, src_h), (0, src_h)]
    rows, rhs = [], []
    for (x, y), (u, v) in zip(quad, src):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        rhs.append(u)
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        rhs.append(v)
    coeffs = np.linalg.solve(np.array(rows, dtype=float),
                             np.array(rhs, dtype=float))
    return tuple(coeffs)


def warp_page(page, quad):
    small = page.resize((SMALL_W, SMALL_H), Image.LANCZOS)
    coeffs = perspective_coeffs(quad, SMALL_W, SMALL_H)
    return small.transform((CANVAS, CANVAS), Image.PERSPECTIVE, coeffs,
                           Image.BICUBIC, fillcolor=(0, 0, 0, 0))


def fold_shadow(page, spine):
    """Black gradient 90px from the spine edge, alpha 110 -> 0 quadratic."""
    w, h = page.size
    alphas = (110.0 * (1.0 - np.linspace(0, 1, 90)) ** 2).astype(np.uint8)
    strip = Image.fromarray(np.tile(alphas[None, :], (h, 1)), mode="L")
    if spine == "right":
        strip = strip.transpose(Image.FLIP_LEFT_RIGHT)
        x0 = w - 90
    else:
        x0 = 0
    overlay = Image.new("RGBA", page.size, (0, 0, 0, 0))
    overlay.paste(Image.new("RGBA", (90, h), (0, 0, 0, 255)), (x0, 0), strip)
    page.alpha_composite(overlay)


# ---------------------------------------------------------------- illustrations
def illust_city(d, w, h, rng):
    """Dusk city block: navy->orange sky, dark buildings, lit windows,
    grey smoke, orange explosion. Flat vector shapes."""
    top, bot = (24, 34, 68), (233, 112, 38)
    bands = 40
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(int(round(top[c] + (bot[c] - top[c]) * t)) for c in range(3))
        d.rectangle([0, int(i * h / bands), w, int((i + 1) * h / bands)],
                    fill=col)
    x = 0
    while x < w:
        bw = rng.randint(int(w * 0.08), int(w * 0.16))
        bh = rng.randint(int(h * 0.30), int(h * 0.62))
        d.rectangle([x, h - bh, x + bw, h], fill=(26, 26, 34))
        for wy in range(int(h - bh) + 12, h - 10, 26):
            for wx in range(x + 8, x + bw - 8, 22):
                if rng.random() < 0.45:
                    d.rectangle([wx, wy, wx + 10, wy + 14], fill=(255, 211, 77))
        x += bw + rng.randint(0, int(w * 0.03))
    for (sx, sy, sr) in [(w * 0.30, h * 0.30, 26), (w * 0.34, h * 0.24, 34),
                         (w * 0.28, h * 0.18, 22), (w * 0.38, h * 0.28, 18)]:
        for (ox, oy, orr, col) in [
                (0, 0, 1.0, (150, 150, 150)),
                (-0.55, 0.25, 0.62, (168, 168, 168)),
                (0.55, 0.3, 0.58, (132, 132, 132))]:
            r = sr * orr
            d.ellipse([sx + ox * sr - r, sy + oy * sr - r,
                       sx + ox * sr + r, sy + oy * sr + r], fill=col)
    ex, ey = w * 0.55, h * 0.52
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.polygon([(ex, ey),
                   (ex + 72 * math.cos(a), ey + 72 * math.sin(a)),
                   (ex + 22 * math.cos(a + 0.35), ey + 22 * math.sin(a + 0.35))],
                  fill=(255, 122, 26))
    d.ellipse([ex - 46, ey - 46, ex + 46, ey + 46], fill=(255, 122, 26))
    d.ellipse([ex - 26, ey - 26, ex + 26, ey + 26], fill=(255, 196, 66))


def illust_tower(d, w, h, rng):
    """Brown tower with lit windows, falling debris lines."""
    d.rectangle([0, 0, w, h], fill=(233, 226, 212))
    d.rectangle([0, int(h * 0.82), w, h], fill=(120, 110, 95))
    tw = w * 0.30
    x0 = (w - tw) / 2
    x1 = (w + tw) / 2
    d.rectangle([x0, h * 0.12, x1, h * 0.84], fill=(122, 74, 43))
    d.polygon([(x0, h * 0.12), (w / 2, h * 0.02), (x1, h * 0.12)],
              fill=(96, 56, 32))
    for row in range(6):
        wy = int(h * 0.18) + row * int(h * 0.11)
        for col in range(2):
            wx = int(x0 + tw * 0.22) + col * int(tw * 0.36)
            if rng.random() < 0.7:
                d.rectangle([wx, wy, wx + int(tw * 0.16), wy + int(h * 0.05)],
                            fill=(255, 211, 77))
    for _ in range(14):
        dx = rng.uniform(0, w)
        dy = rng.uniform(h * 0.05, h * 0.75)
        ln = rng.uniform(8, 20)
        d.line([(dx, dy), (dx - ln * 0.5, dy + ln)], fill=(60, 50, 44), width=3)
    for _ in range(8):
        dx = rng.uniform(w * 0.1, w * 0.9)
        dy = rng.uniform(h * 0.84, h * 0.95)
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(90, 80, 70))


def illust_train(d, w, h, rng):
    """Red train on grey rails, green hills, light blue sky."""
    d.rectangle([0, 0, w, int(h * 0.55)], fill=(170, 208, 232))
    d.ellipse([w * 0.72, h * 0.06, w * 0.86, h * 0.20], fill=(255, 220, 120))
    d.ellipse([-w * 0.25, h * 0.42, w * 0.55, h * 0.95], fill=(88, 164, 71))
    d.ellipse([w * 0.45, h * 0.48, w * 1.25, h * 1.0], fill=(70, 138, 58))
    ry = int(h * 0.68)
    d.rectangle([0, ry, w, ry + 6], fill=(140, 140, 140))
    d.rectangle([0, ry + 22, w, ry + 28], fill=(140, 140, 140))
    for tx in range(6, w, 26):
        d.rectangle([tx, ry, tx + 8, ry + 28], fill=(110, 110, 110))
    ty0 = ry - 52
    d.rounded_rectangle([w * 0.10, ty0, w * 0.90, ry], radius=10,
                        fill=(196, 52, 38))
    for i in range(4):
        wx = int(w * 0.16) + i * int(w * 0.18)
        d.rounded_rectangle([wx, ty0 + 10, wx + int(w * 0.11), ty0 + 28],
                            radius=4, fill=(190, 225, 240))
    for wx in [int(w * 0.22), int(w * 0.50), int(w * 0.78)]:
        d.ellipse([wx - 11, ry - 4, wx + 11, ry + 18], fill=(40, 40, 40))


def draw_circle_image(page, cx, cy, r, illust, seed):
    """Illustration clipped to a circle, with a 14px yellow ring."""
    layer = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    illust(d, 2 * r, 2 * r, random.Random(seed))
    mask = Image.new("L", (2 * r, 2 * r), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    page.paste(layer, (cx - r, cy - r), mask)
    pd = ImageDraw.Draw(page)
    pd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=YELLOW, width=14)


def draw_caption(page, draw, number, text, x, y, color, size0, width):
    """Yellow numbered badge + headline; shrink 1px until it fits 2 lines."""
    badge = size0
    font, lines = fit_lines(draw, text, size0, 10, width - badge - 12, 2)
    draw.rounded_rectangle([x, y, x + badge, y + badge], radius=badge // 4,
                           fill=YELLOW)
    nfont = ImageFont.truetype(ARIAL, max(10, int(badge * 0.62)))
    draw.text((x + badge / 2, y + badge / 2), str(number), font=nfont,
              fill=INK, anchor="mm")
    tx = x + badge + 12
    lh = leading(font)
    for i, line in enumerate(lines):
        draw.text((tx, y + i * lh), line, font=font, fill=color, anchor="la")


# ---------------------------------------------------------------- left page
def build_left_page():
    page = Image.new("RGBA", (PAGE_W, PAGE_H), WHITE + (255,))
    draw = ImageDraw.Draw(page)
    draw.polygon([(400, 0), (1000, 0), (1000, 1300), (670, 1300)], fill=DARK)
    for box in [(470, 120, 980, 380), (20, 650, 260, 880),
                (560, 600, 990, 1030)]:
        draw.ellipse(box, fill=YELLOW)
    draw_circle_image(page, 570, 520, 340, illust_city, 11)
    draw_circle_image(page, 330, 285, 140, illust_tower, 22)
    draw_circle_image(page, 765, 930, 140, illust_train, 33)
    draw_caption(page, draw, 1, HEADLINES[0], 430, 30, WHITE, 44, 550)
    draw_caption(page, draw, 2, HEADLINES[1], 30, 30, INK, 30, 350)
    draw_caption(page, draw, 3, HEADLINES[2], 590, 1090, WHITE, 34, 400)
    # date block, Georgia Bold, stacked upward from baseline y=1160
    rows = [("THURSDAY", GREY_MID), ("3 DECEMBER", GREY_DARK), ("2026", INK)]
    fonts = [fit_width(draw, text, GEORGIA, 520, 150) for text, _ in rows]
    baseline = 1160
    for (text, color), font in zip(reversed(rows), reversed(fonts)):
        draw.text((44, baseline), text, font=font, fill=color, anchor="ls")
        asc, desc = font.getmetrics()
        baseline -= asc + desc + 8
    # footer: yellow bar with white label, red page-number box "14"
    draw.rectangle([420, 1190, 1000, 1250], fill=YELLOW)
    label = "WORLD NEWS · 40"
    lfont = ImageFont.truetype(ARIAL, 30)
    tw = draw.textlength(label, font=lfont)
    draw.rounded_rectangle([440, 1202, 440 + int(tw) + 36, 1238], radius=6,
                           fill=WHITE)
    draw.text((458, 1220), label, font=lfont, fill=INK, anchor="lm")
    draw.rectangle([40, 1205, 85, 1250], fill=RED)
    rfont = ImageFont.truetype(ARIAL, 28)
    draw.text((62, 1227), "14", font=rfont, fill=WHITE, anchor="mm")
    fold_shadow(page, "right")
    return page


# ---------------------------------------------------------------- right page
def build_right_page():
    page = Image.new("RGBA", (PAGE_W, PAGE_H), DARK + (255,))
    draw = ImageDraw.Draw(page)
    hfont = ImageFont.truetype(ARIAL, 34)
    draw.text((40, 50), "ALSO ON THURSDAY 3 DECEMBER", font=hfont,
              fill=YELLOW, anchor="la")
    columns = [(40, list(enumerate(HEADLINES[3:16], start=4))),
               (355, list(enumerate(HEADLINES[16:28], start=17))),
               (670, list(enumerate(HEADLINES[28:40], start=29)))]
    nfont = ImageFont.truetype(ARIAL, 16)
    for x, items in columns:
        for k, (num, text) in enumerate(items):
            y = 92 + k * 83
            draw.ellipse([x, y, x + 26, y + 26], fill=YELLOW)
            draw.text((x + 13, y + 13), str(num), font=nfont, fill=INK,
                      anchor="mm")
            font, lines = fit_lines(draw, text, 23, 13, 254, 3, max_height=76)
            lh = leading(font)
            for i, line in enumerate(lines):
                draw.text((x + 36, y + i * lh), line, font=font, fill=WHITE,
                          anchor="la")
            draw.line([(x, y + 77), (x + 290, y + 77)], fill=SEPARATOR,
                      width=2)
    draw.rectangle([0, 1190, 1000, 1250], fill=YELLOW)
    sfont = ImageFont.truetype(ARIAL, 20)
    draw.text((40, 1220), "Sources: Reuters · BBC · Al Jazeera · NASA · GOV.UK ...",
              font=sfont, fill=INK, anchor="lm")
    draw.rectangle([940, 1205, 985, 1250], fill=RED)
    rfont = ImageFont.truetype(ARIAL, 28)
    draw.text((962, 1227), "15", font=rfont, fill=WHITE, anchor="mm")
    fold_shadow(page, "left")
    return page


# ---------------------------------------------------------------- scene
def build_scene():
    rng = np.random.default_rng(0)
    noise = rng.integers(0, 256, size=(10, 10), dtype=np.uint8)
    noise_img = Image.fromarray(noise, mode="L").resize(
        (CANVAS, CANVAS), Image.BICUBIC)
    base = np.asarray(Image.new("RGB", (CANVAS, CANVAS), MAUVE),
                      dtype=np.float32)
    grain = np.asarray(noise_img, dtype=np.float32)
    arr = (0.88 * base + 0.12 * grain[:, :, None]).astype(np.uint8)
    scene = Image.fromarray(arr, mode="RGB").convert("RGBA")
    # blurred shadow under the book (outline shifted +34px, alpha 150)
    mask = Image.new("L", (CANVAS, CANVAS), 0)
    md = ImageDraw.Draw(mask)
    md.polygon([(x, y + 34) for x, y in BOOK_OUTLINE], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(22))
    mask = mask.point(lambda v: int(v * 150 / 255))
    scene.paste(Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 255)),
                (0, 0), mask)
    # 7 page-edge polygons, shifted down i*1.2px
    ed = ImageDraw.Draw(scene)
    for i in range(6, -1, -1):
        pts = [(x, y + i * 1.2) for x, y in BOOK_OUTLINE]
        ed.polygon(pts, fill=PAGE_EDGE + (255,), outline=PAGE_EDGE_LINE + (255,))
    return scene


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "entry.png")
    left = build_left_page()
    right = build_right_page()
    scene = build_scene()
    scene.alpha_composite(warp_page(left, LEFT_QUAD))
    scene.alpha_composite(warp_page(right, RIGHT_QUAD))
    scene.convert("RGB").save(out_path, format="PNG")
    print("wrote %s" % out_path)


if __name__ == "__main__":
    main()
