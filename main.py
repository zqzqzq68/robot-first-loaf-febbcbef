"""A tiny flour-dusted robot proudly presents its very lopsided first loaf."""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersampling factor, downscaled at the end for soft edges
W = 1024 * S
H = 1024 * S


def xy(points):
    return [(x * S, y * S) for x, y in points]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ellipse(d, bounds, **kw):
    d.ellipse(box(*bounds), **kw)


def rrect(d, bounds, radius, **kw):
    d.rounded_rectangle(box(*bounds), radius=radius * S, **kw)


def line(d, points, fill, width):
    d.line(xy(points), fill=fill, width=max(1, int(width * S)), joint="curve")


def poly(d, points, **kw):
    d.polygon(xy(points), **kw)


def font(size):
    try:
        return ImageFont.load_default(size=int(size * S))
    except TypeError:
        return ImageFont.load_default()


def vertical_gradient(top, bottom):
    strip = Image.new("RGB", (1, H), top)
    px = strip.load()
    for y in range(H):
        t = y / max(1, H - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return strip.resize((W, H))


def soft_shadow(base, bounds, blur=18, alpha=90):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(*bounds), fill=(70, 38, 20, alpha))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * S)))


def draw_kitchen(img):
    d = ImageDraw.Draw(img, "RGBA")
    # warm wall tiles, kept faint so the robot stays the whole story
    for row in range(6):
        for col in range(8):
            x = col * 128 + (64 if row % 2 else 0)
            y = 36 + row * 104
            rrect(d, (x + 5, y + 5, x + 123, y + 99), 14,
                  fill=(255, 244, 214, 52), outline=(214, 164, 110, 42), width=2 * S)
    # arched morning window, upper left
    rrect(d, (64, 70, 300, 410), 108, fill=(255, 226, 160, 255),
          outline=(146, 92, 54, 255), width=10 * S)
    rrect(d, (88, 94, 276, 386), 88, fill=(255, 240, 196, 255))
    ellipse(d, (196, 128, 258, 190), fill=(255, 190, 84, 255))
    poly(d, [(88, 386), (88, 310), (170, 262), (244, 322), (276, 300), (276, 386)],
         fill=(190, 205, 150, 255))
    line(d, [(182, 96), (182, 384)], (146, 92, 54, 255), 7)
    line(d, [(90, 244), (274, 244)], (146, 92, 54, 255), 7)
    # a little shelf with jars, upper right
    rrect(d, (742, 238, 968, 258), 8, fill=(146, 92, 54, 255))
    for x, h, c in [(762, 74, (231, 111, 81)), (838, 96, (42, 157, 143)),
                    (914, 62, (233, 196, 106))]:
        rrect(d, (x, 238 - h, x + 46, 238), 12, fill=c + (255,))
        rrect(d, (x + 4, 232 - h, x + 42, 244 - h), 6, fill=(90, 58, 38, 255))
        ellipse(d, (x + 10, 238 - h + 18, x + 36, 238 - h + 44),
                fill=(255, 248, 230, 235))
    # hanging pans, small and out of the way
    for cx, cy, r in [(806, 96, 38), (902, 82, 30)]:
        line(d, [(cx, 0), (cx, cy - r)], (90, 58, 38, 255), 5)
        ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill=(84, 92, 104, 255),
                outline=(52, 58, 68, 255), width=5 * S)
        ellipse(d, (cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12),
                fill=(126, 138, 152, 255))
    # counter the robot stands on, so it reads as genuinely tiny
    poly(d, [(0, 842), (1024, 842), (1024, 1024), (0, 1024)], fill=(166, 106, 62, 255))
    poly(d, [(0, 842), (1024, 842), (1024, 878), (0, 878)], fill=(196, 132, 78, 255))
    for i in range(7):
        y = 900 + i * 18
        line(d, [(0, y), (1024, y - 6)], (138, 84, 48, 120), 3)
    # flour spill and a tipped scoop on the counter
    ellipse(d, (150, 856, 470, 930), fill=(255, 252, 244, 235))
    ellipse(d, (610, 880, 930, 950), fill=(255, 252, 244, 200))
    poly(d, [(128, 900), (214, 872), (232, 902), (156, 928)], fill=(42, 157, 143, 255))
    line(d, [(214, 880), (268, 856)], (42, 157, 143, 255), 16)
    ellipse(d, (150, 866, 224, 902), fill=(255, 252, 244, 255))


def draw_loaf(img):
    """The comic star: one side ballooned, the other side drooping sadly."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    crust = (196, 116, 44, 255)
    crust_dark = (150, 78, 30, 255)
    # lopsided silhouette: giant left dome, long thin droop to the right
    body = [(302, 432), (290, 362), (318, 292), (386, 240), (478, 216),
            (572, 224), (640, 266), (700, 312), (788, 344), (842, 384),
            (840, 422), (788, 454), (696, 472), (556, 488), (418, 488),
            (334, 470)]
    poly(d, body, fill=crust)
    # golden top light on the big dome
    ellipse(d, (338, 238, 610, 392), fill=(226, 154, 72, 255))
    ellipse(d, (392, 252, 560, 340), fill=(240, 178, 96, 255))
    # droopy right end, a shade paler, as if it gave up rising
    poly(d, [(640, 292), (770, 330), (838, 372), (842, 414), (792, 452),
             (690, 468), (648, 420), (636, 348)], fill=(214, 142, 66, 255))
    # crust outline drawn as a closed stroke over the silhouette
    line(d, body + [body[0]], crust_dark, 9)
    # three proud scoring slashes, each more crooked than the last
    for pts in [[(392, 330), (452, 292), (522, 282)],
                [(420, 386), (496, 344), (574, 338)],
                [(618, 392), (688, 372), (758, 388)]]:
        line(d, pts, (255, 232, 186, 255), 13)
        line(d, [(x, y + 10) for x, y in pts], (160, 88, 34, 150), 5)
    # flour dusting settled on top
    rng = random.Random(11)
    for _ in range(90):
        x = rng.uniform(330, 800)
        y = rng.uniform(238, 430)
        r = rng.uniform(3, 10)
        ellipse(d, (x - r, y - r * 0.6, x + r, y + r * 0.6),
                fill=(255, 250, 238, rng.randint(90, 220)))
    # tilt the whole loaf so the droop really sags toward the counter
    tilted = layer.rotate(7, resample=Image.BICUBIC, center=(512 * S, 360 * S))
    img.alpha_composite(tilted, (0, -52 * S))
    # steam curls rising from the warm crust
    d = ImageDraw.Draw(img, "RGBA")
    for cx, sway in [(430, -26), (548, 30), (668, -18)]:
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((cx + math.sin(t * 5.2) * 22 + sway * t, 150 - t * 104))
        line(d, pts, (255, 255, 255, 205), 13)
        line(d, pts, (255, 255, 255, 120), 24)


def draw_robot(img):
    d = ImageDraw.Draw(img, "RGBA")
    shell = (244, 241, 222, 255)
    teal = (38, 143, 132, 255)
    teal_dark = (24, 102, 96, 255)
    ink = (43, 45, 66, 255)
    soft_shadow(img, (330, 856, 700, 922), blur=16, alpha=105)
    d = ImageDraw.Draw(img, "RGBA")
    # legs: one planted, one up on tiptoe against the loaf's weight
    line(d, [(472, 800), (458, 872)], teal_dark, 34)
    line(d, [(566, 800), (612, 856)], teal_dark, 34)
    ellipse(d, (402, 858, 502, 896), fill=(231, 111, 81, 255),
            outline=ink, width=5 * S)
    ellipse(d, (584, 842, 676, 878), fill=(231, 111, 81, 255),
            outline=ink, width=5 * S)
    # round little body, leaning back under its burden
    ellipse(d, (386, 612, 654, 842), fill=shell, outline=ink, width=7 * S)
    ellipse(d, (424, 648, 616, 812), fill=(255, 252, 240, 255))
    # apron with a floury handprint
    poly(d, [(452, 676), (592, 676), (618, 806), (426, 806)], fill=teal)
    line(d, [(452, 676), (592, 676), (618, 806), (426, 806), (452, 676)], teal_dark, 6)
    ellipse(d, (492, 722, 548, 782), fill=(255, 252, 244, 235))
    for fx in (496, 514, 532, 548):
        ellipse(d, (fx - 8, 700, fx + 8, 736), fill=(255, 252, 244, 235))
    # heart-shaped oven mitt pocket button
    ellipse(d, (508, 640, 536, 668), fill=(231, 111, 81, 255), outline=ink, width=4 * S)
    # arms stretched high, mittens gripping the loaf from underneath
    line(d, [(420, 672), (338, 540), (330, 470)], teal_dark, 36)
    line(d, [(624, 672), (706, 548), (716, 478)], teal_dark, 36)
    # neck ring and big earnest head
    rrect(d, (482, 596, 562, 640), 16, fill=teal_dark)
    ellipse(d, (356, 392, 688, 650), fill=shell, outline=ink, width=8 * S)
    # ear caps
    ellipse(d, (332, 492, 386, 566), fill=teal, outline=ink, width=6 * S)
    ellipse(d, (658, 492, 712, 566), fill=teal, outline=ink, width=6 * S)
    ellipse(d, (350, 514, 370, 544), fill=(233, 196, 106, 255))
    ellipse(d, (674, 514, 694, 544), fill=(233, 196, 106, 255))
    # face screen
    rrect(d, (396, 436, 648, 606), 92, fill=(38, 48, 72, 255))
    rrect(d, (412, 450, 632, 592), 80, fill=(52, 66, 96, 255))
    # huge hopeful eyes, pupils lifted toward the loaf
    for cx in (476, 568):
        ellipse(d, (cx - 40, 478, cx + 40, 556), fill=(255, 255, 255, 255))
        ellipse(d, (cx - 19, 484, cx + 19, 528), fill=ink)
        ellipse(d, (cx - 12, 488, cx + 4, 506), fill=(255, 255, 255, 255))
        ellipse(d, (cx + 6, 512, cx + 15, 522), fill=(255, 255, 255, 220))
    # raised brows: pure earnest effort
    d.arc(box(432, 448, 520, 500), start=200, end=335, fill=(255, 226, 160, 255),
          width=9 * S)
    d.arc(box(524, 448, 612, 500), start=205, end=340, fill=(255, 226, 160, 255),
          width=9 * S)
    # small open smile of triumph
    d.pieslice(box(486, 528, 560, 592), start=15, end=165, fill=(255, 150, 130, 255))
    line(d, [(488, 552), (558, 552)], (255, 255, 255, 255), 7)
    # rosy cheeks
    ellipse(d, (414, 540, 468, 578), fill=(255, 140, 130, 190))
    ellipse(d, (578, 540, 632, 578), fill=(255, 140, 130, 190))
    # chef hat, knocked charmingly sideways, perched above the face
    hat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat, "RGBA")
    for bounds in [(420, 300, 540, 420), (500, 272, 640, 414), (386, 344, 500, 436)]:
        ellipse(hd, bounds, fill=(255, 253, 246, 255), outline=(198, 188, 168, 255),
                width=5 * S)
    rrect(hd, (404, 392, 646, 452), 24, fill=(255, 253, 246, 255),
          outline=(198, 188, 168, 255), width=6 * S)
    img.alpha_composite(hat.rotate(-9, resample=Image.BICUBIC,
                                   center=(522 * S, 420 * S)))
    d = ImageDraw.Draw(img, "RGBA")
    # flour dusted everywhere: head, hat, shoulders, one cheek smear
    rng = random.Random(23)
    for _ in range(130):
        x = rng.gauss(522, 150)
        y = rng.gauss(520, 190)
        if 396 < x < 648 and 436 < y < 606:
            continue
        r = rng.uniform(3, 13)
        ellipse(d, (x - r, y - r * 0.7, x + r, y + r * 0.7),
                fill=(255, 255, 255, rng.randint(120, 235)))
    ellipse(d, (588, 548, 640, 584), fill=(255, 255, 255, 215))
    ellipse(d, (402, 452, 448, 486), fill=(255, 255, 255, 200))


def draw_sign_and_sparkles(img):
    d = ImageDraw.Draw(img, "RGBA")
    # little chalkboard propped on the counter, announcing the achievement
    poly(d, [(742, 742), (962, 722), (972, 856), (752, 876)], fill=(64, 74, 70, 255))
    poly(d, [(742, 742), (962, 722), (972, 856), (752, 876)], outline=(120, 80, 46, 255))
    line(d, [(742, 742), (962, 722), (972, 856), (752, 876), (742, 742)],
         (146, 92, 54, 255), 12)
    label = "FIRST LOAF!"
    f = font(34)
    tw = d.textlength(label, font=f)
    d.text(((857 * S - tw / 2), 758 * S), label, font=f, fill=(255, 248, 224, 255))
    sub = "(mostly round)"
    f2 = font(25)
    tw2 = d.textlength(sub, font=f2)
    d.text(((857 * S - tw2 / 2), 812 * S), sub, font=f2, fill=(255, 226, 170, 255))
    # a rolling pin resting at the left, dusted white
    line(d, [(84, 800), (286, 776)], (222, 178, 124, 255), 44)
    line(d, [(52, 806), (96, 800)], (146, 92, 54, 255), 20)
    line(d, [(278, 778), (322, 770)], (146, 92, 54, 255), 20)
    rng = random.Random(7)
    for _ in range(36):
        x = rng.uniform(96, 282)
        y = rng.uniform(758, 796)
        r = rng.uniform(3, 9)
        ellipse(d, (x - r, y - r * 0.6, x + r, y + r * 0.6),
                fill=(255, 255, 255, rng.randint(120, 230)))
    # pride sparkles around the loaf
    for cx, cy, r in [(252, 300, 26), (796, 262, 30), (858, 470, 22),
                      (196, 520, 20), (700, 150, 18)]:
        pts = [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
               (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
               (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
               (cx - r * 0.28, cy - r * 0.28)]
        poly(d, pts, fill=(255, 196, 64, 255))


def main():
    img = vertical_gradient((255, 232, 196), (255, 205, 158)).convert("RGBA")
    draw_kitchen(img)
    draw_robot(img)
    draw_loaf(img)
    # redraw the mittens in front of the crust so the grip reads clearly
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy in [(330, 432), (718, 440)]:
        ellipse(d, (cx - 42, cy - 36, cx + 42, cy + 40), fill=(231, 111, 81, 255),
                outline=(43, 45, 66, 255), width=6 * S)
        line(d, [(cx - 30, cy + 18), (cx + 30, cy + 18)], (255, 244, 214, 255), 10)
    draw_sign_and_sparkles(img)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    target = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        target = "entry.png"
    out.save(target, "PNG", optimize=True)


if __name__ == "__main__":
    main()
