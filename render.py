"""Draw the Night Shift Operator mission patch.

Retro-futuristic emblem, screen-print palette: deep navy field, cream
moon and robot, signal orange orbit, teal accents. Everything is drawn
with bold silhouettes at 4x and downsampled, so the patch stays crisp
and readable at sleeve size. Lettering is set in a heavy grotesque and
arched by hand, letter by letter, so spelling is exact.
"""

import math

from PIL import Image, ImageDraw, ImageFont

S = 4                      # supersample factor
W = 1024 * S
NAVY = (13, 27, 56)
NAVY2 = (20, 42, 82)
CREAM = (246, 231, 196)
ORANGE = (242, 118, 46)
TEAL = (46, 196, 182)
RED = (214, 64, 64)
INK = (10, 18, 38)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COND = "/usr/share/fonts/truetype/noto/NotoSans-CondensedExtraBold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def star(d, cx, cy, r, fill):
    """Four-point sparkle star."""
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.28
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill)


def arc_text(img, text, cx, cy, radius, size, fill, flip=False):
    """Set text along a circular arc, centred at top (or bottom)."""
    f = font(COND, size)
    widths = []
    probe = ImageDraw.Draw(img)
    for ch in text:
        box = probe.textbbox((0, 0), ch, font=f)
        widths.append(box[2] - box[0] + 6 * S)
    total = sum(widths)
    span = total / radius
    ang = -math.pi / 2 - span / 2
    if flip:
        ang = math.pi / 2 + span / 2
    for ch, w in zip(text, widths):
        step = w / radius
        mid = ang + (step / 2 if not flip else -step / 2)
        x = cx + radius * math.cos(mid)
        y = cy + radius * math.sin(mid)
        tile = Image.new("RGBA", (int(w * 2), int(size * S * 2)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((tile.width / 2, tile.height / 2), ch, font=f,
                fill=fill + (255,), anchor="mm")
        rot = -math.degrees(mid) - 90
        if flip:
            rot = -math.degrees(mid) + 90
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=True)
        img.paste(tile, (int(x - tile.width / 2), int(y - tile.height / 2)),
                  tile)
        ang += step if not flip else -step


def draw():
    img = Image.new("RGB", (W, W), (8, 14, 32))
    d = ImageDraw.Draw(img)
    c = W // 2

    # --- patch body: stitched double ring on navy ---
    d.ellipse([28 * S, 28 * S, W - 28 * S, W - 28 * S], fill=ORANGE)
    d.ellipse([52 * S, 52 * S, W - 52 * S, W - 52 * S], fill=NAVY)
    # stitch dashes
    for i in range(72):
        a = 2 * math.pi * i / 72
        r = 472 * S
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        d.ellipse([x - 5 * S, y - 5 * S, x + 5 * S, y + 5 * S], fill=CREAM)
    d.ellipse([92 * S, 92 * S, W - 92 * S, W - 92 * S],
              outline=TEAL, width=5 * S)

    # --- inner sky disc with retro horizon bands ---
    sky = Image.new("RGB", (W, W), NAVY2)
    sd = ImageDraw.Draw(sky)
    for i, col in enumerate([(16, 36, 74), (20, 48, 92), (24, 62, 108),
                             (28, 78, 122)]):
        y0 = (300 + i * 95) * S
        sd.rectangle([0, y0, W, y0 + 95 * S], fill=col)
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(
        [150 * S, 150 * S, W - 150 * S, W - 150 * S], fill=255)
    img.paste(sky, (0, 0), mask)
    d = ImageDraw.Draw(img)

    # stars
    for x, y, r in [(250, 300, 16), (790, 270, 20), (720, 420, 12),
                    (300, 470, 11), (845, 520, 13), (205, 590, 12),
                    (660, 235, 11), (390, 240, 10)]:
        star(d, x * S, y * S, r * S, CREAM)
    for x, y in [(520, 215), (610, 300), (240, 390), (815, 640),
                 (185, 700), (700, 610)]:
        d.ellipse([(x - 6) * S, (y - 6) * S, (x + 6) * S, (y + 6) * S],
                  fill=TEAL)

    # --- big crescent moon cradling the operator ---
    d.ellipse([232 * S, 238 * S, 792 * S, 798 * S], fill=CREAM)
    d.ellipse([352 * S, 196 * S, 862 * S, 706 * S], fill=(20, 48, 92))
    # moon craters on the crescent
    for x, y, r in [(300, 420, 26), (330, 560, 18), (285, 650, 14)]:
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S],
                  fill=(226, 205, 162))

    # --- orbit ring + satellite, behind robot head ---
    d.arc([205 * S, 330 * S, 835 * S, 700 * S], start=195, end=345,
          fill=ORANGE, width=13 * S)
    sx, sy = 800 * S, 392 * S
    d.ellipse([sx - 17 * S, sy - 17 * S, sx + 17 * S, sy + 17 * S],
              fill=ORANGE)
    d.ellipse([sx - 7 * S, sy - 7 * S, sx + 7 * S, sy + 7 * S], fill=CREAM)

    # --- robot operator head: cream dome, navy face, radar eye ---
    # antenna with signal dot
    d.line([512 * S, 318 * S, 512 * S, 262 * S], fill=CREAM, width=14 * S)
    d.ellipse([488 * S, 214 * S, 536 * S, 262 * S], fill=RED)
    d.ellipse([500 * S, 226 * S, 524 * S, 250 * S], fill=CREAM)
    # ear pods
    for x0 in (348, 628):
        d.rounded_rectangle([x0 * S, 452 * S, (x0 + 48) * S, 548 * S],
                            radius=20 * S, fill=TEAL)
    # dome
    d.rounded_rectangle([382 * S, 318 * S, 642 * S, 618 * S],
                        radius=118 * S, fill=CREAM)
    # face screen
    d.rounded_rectangle([414 * S, 368 * S, 610 * S, 560 * S],
                        radius=84 * S, fill=INK)
    # single radar eye: rings + sweep + pupil
    ex, ey = 512 * S, 452 * S
    for r, col, wd in [(74, TEAL, 7), (50, TEAL, 5)]:
        d.ellipse([ex - r * S, ey - r * S, ex + r * S, ey + r * S],
                  outline=col, width=wd * S)
    d.pieslice([ex - 74 * S, ey - 74 * S, ex + 74 * S, ey + 74 * S],
               start=-70, end=-8, fill=(46, 196, 182))
    d.ellipse([ex - 26 * S, ey - 26 * S, ex + 26 * S, ey + 26 * S],
              fill=ORANGE)
    d.ellipse([ex - 10 * S, ey - 10 * S, ex + 10 * S, ey + 10 * S],
              fill=CREAM)
    # calm mouth line + cheek lights
    d.arc([472 * S, 500 * S, 552 * S, 556 * S], start=25, end=155,
          fill=TEAL, width=9 * S)
    for x in (442, 582):
        d.ellipse([(x - 11) * S, 512 * S, (x + 11) * S, 534 * S], fill=RED)
    # collar / shoulders
    d.rounded_rectangle([428 * S, 600 * S, 596 * S, 662 * S],
                        radius=28 * S, fill=ORANGE)
    d.ellipse([494 * S, 614 * S, 530 * S, 650 * S], fill=CREAM)
    star(d, 512 * S, 632 * S, 13 * S, NAVY)

    # front arc of orbit, crossing low
    d.arc([205 * S, 330 * S, 835 * S, 700 * S], start=18, end=162,
          fill=ORANGE, width=13 * S)

    # --- lettering ---
    arc_text(img, "NIGHT SHIFT", c, c, 390 * S, 70, CREAM)
    arc_text(img, "OPERATOR", c, c, 390 * S, 70, CREAM, flip=True)
    d = ImageDraw.Draw(img)
    for x in (150, 874):  # side rivets
        star(d, x * S, 512 * S, 20 * S, ORANGE)

    # bottom banner with hours
    d.rounded_rectangle([302 * S, 712 * S, 722 * S, 780 * S],
                        radius=32 * S, fill=ORANGE)
    d.rounded_rectangle([302 * S, 712 * S, 722 * S, 780 * S],
                        radius=32 * S, outline=CREAM, width=5 * S)
    d.text((512 * S, 748 * S), "AUTONOMOUS 00-06", font=font(COND, 44),
           fill=INK, anchor="mm")

    return img.resize((1024, 1024), Image.LANCZOS)


if __name__ == "__main__":
    draw().save("picture.png", optimize=True)
    print("wrote picture.png")
