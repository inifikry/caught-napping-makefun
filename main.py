#!/usr/bin/env python3
"""Caught Napping on the Job.

Draws a wordless 1024x1024 PNG: Santa's reindeer fast asleep on
Christmas Eve, harness half on, sleigh waiting, alarm clock at midnight.
Pure Pillow, deterministic, no network, no text in the picture.
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 3  # supersampling factor
W = H = 1024
OUT = "/output/entry.png"

INK = (43, 29, 22)
SKY_TOP = (18, 32, 72)
SKY_LOW = (58, 96, 150)
SNOW = (238, 245, 255)
SNOW_SHADE = (196, 216, 242)
BROWN = (150, 96, 58)
BROWN_DARK = (116, 70, 40)
CREAM = (240, 214, 178)
RED = (196, 38, 44)
RED_DARK = (150, 26, 34)
GOLD = (246, 190, 60)
GREEN = (38, 116, 74)
GREEN_DARK = (26, 86, 54)


def sc(v):
    return int(round(v * S))


def box(b):
    return [sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])]


def pts(p):
    return [(sc(x), sc(y)) for x, y in p]


class Pen:
    def __init__(self, draw):
        self.d = draw

    def ellipse(self, b, fill, outline=INK, width=6):
        self.d.ellipse(box(b), fill=fill, outline=outline,
                       width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=6):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def polygon(self, p, fill, outline=INK, width=6):
        self.d.polygon(pts(p), fill=fill)
        if outline:
            self.d.line(pts(p + [p[0]]), fill=outline, width=sc(width),
                        joint="curve")

    def line(self, p, fill=INK, width=6):
        self.d.line(pts(p), fill=fill, width=sc(width), joint="curve")
        for x, y in (p[0], p[-1]):
            r = width / 2
            self.d.ellipse(box((x - r, y - r, x + r, y + r)), fill=fill)

    def arc(self, b, start, end, fill=INK, width=6):
        self.d.arc(box(b), start, end, fill=fill, width=sc(width))

    def rrect(self, b, radius, fill, outline=INK, width=6):
        self.d.rounded_rectangle(box(b), radius=sc(radius), fill=fill,
                                 outline=outline, width=sc(width))

    def curve(self, p0, p1, p2, fill=INK, width=6, steps=40):
        """Quadratic bezier through control point p1."""
        path = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            path.append((x, y))
        self.line(path, fill=fill, width=width)


def background(p):
    d = p.d
    for y in range(H):
        t = y / H
        col = tuple(int(SKY_TOP[i] + (SKY_LOW[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        d.rectangle([0, sc(y), sc(W), sc(y + 1)], fill=col)
    rng = random.Random(20261224)
    for _ in range(150):
        x, y = rng.uniform(8, 1016), rng.uniform(8, 560)
        r = rng.uniform(1.6, 4.2)
        p.circle(x, y, r, (255, 250, 220), outline=None)
    # Crescent moon, top left.
    p.circle(150, 138, 62, (252, 240, 196), outline=None)
    p.circle(180, 116, 52, (24, 42, 88), outline=None)
    # Distant snowy hills.
    p.ellipse((-260, 600, 560, 900), (168, 196, 232), outline=None)
    p.ellipse((480, 620, 1300, 920), (182, 206, 238), outline=None)
    # Pine trees framing the scene.
    for cx, base, h in ((58, 760, 300), (128, 790, 210), (968, 780, 260)):
        p.polygon([(cx - 16, base), (cx + 16, base),
                   (cx + 12, base - 60), (cx - 12, base - 60)], BROWN_DARK)
        for i, frac in enumerate((1.0, 0.72, 0.46)):
            wdt = 92 * frac
            y0 = base - 40 - i * (h * 0.26)
            y1 = y0 - h * 0.42
            p.polygon([(cx - wdt, y0), (cx + wdt, y0), (cx, y1)],
                      GREEN_DARK if i % 2 else GREEN)
            p.polygon([(cx - wdt * 0.55, y0 - h * 0.16),
                       (cx + wdt * 0.55, y0 - h * 0.16),
                       (cx, y1 + h * 0.10)], SNOW, outline=None)
    # Snow ground.
    p.ellipse((-220, 690, 1240, 1120), SNOW, outline=None)
    p.ellipse((60, 880, 620, 1030), SNOW_SHADE, outline=None)
    p.ellipse((640, 900, 1080, 1040), SNOW_SHADE, outline=None)


def gift_pillow(p):
    """The present the reindeer uses as a pillow."""
    p.rrect((66, 648, 316, 806), 14, RED)
    p.rrect((66, 648, 316, 700), 14, RED_DARK)
    p.d.rectangle(box((176, 648, 208, 806)), fill=GOLD)
    p.d.rectangle(box((66, 716, 316, 744)), fill=GOLD)
    p.ellipse((132, 596, 196, 656), None, outline=GOLD, width=11)
    p.ellipse((188, 596, 252, 656), None, outline=GOLD, width=11)


def reindeer(p):
    # Tail.
    p.polygon([(596, 618), (668, 578), (640, 668)], BROWN_DARK)
    # Tucked hind leg and hoof.
    p.ellipse((430, 742, 640, 846), BROWN_DARK)
    p.ellipse((588, 786, 668, 848), INK)
    # Big sleeping body.
    p.ellipse((210, 532, 668, 828), BROWN)
    p.ellipse((300, 646, 610, 820), CREAM, outline=None)
    # Front leg stretched out along the snow, hoof at the end.
    p.line([(486, 758), (676, 798)], fill=INK, width=64)
    p.line([(486, 758), (676, 798)], fill=BROWN, width=50)
    p.polygon([(656, 768), (728, 782), (726, 832), (660, 830)], INK)
    # Antlers (behind head).
    for base, tip, flip in (((238, 452), (196, 300), -1),
                            ((308, 446), (330, 292), 1)):
        p.line([base, ((base[0] + tip[0]) / 2 + 14 * flip,
                       (base[1] + tip[1]) / 2), tip],
               fill=(92, 58, 34), width=17)
        for t in (0.38, 0.62, 0.84):
            x = base[0] + (tip[0] - base[0]) * t
            y = base[1] + (tip[1] - base[1]) * t
            p.line([(x, y), (x + 52 * flip, y - 40)],
                   fill=(92, 58, 34), width=12)
    # Ear flopped sideways.
    p.ellipse((330, 470, 430, 534), BROWN_DARK)
    p.ellipse((356, 488, 412, 520), (232, 168, 150), outline=None)
    # Head resting on the gift.
    p.ellipse((96, 430, 392, 690), BROWN)
    # Muzzle.
    p.ellipse((92, 548, 300, 682), CREAM)
    # Glowing red nose, dimmed by sleep.
    p.circle(132, 596, 52, (232, 84, 76), outline=None)
    p.circle(132, 596, 38, (214, 44, 44))
    p.circle(118, 582, 11, (255, 170, 158), outline=None)
    # Closed eye: a peaceful downward curve, plus lashes.
    p.arc((196, 492, 292, 566), 15, 165, width=9)
    p.line([(232, 538), (228, 556)], width=7)
    p.line([(262, 532), (264, 550)], width=7)
    # Sleepy smile and a thread of drool.
    p.arc((150, 596, 246, 664), 20, 120, width=7)
    p.polygon([(196, 648), (216, 648), (208, 706)], (150, 205, 245))
    p.circle(207, 716, 10, (150, 205, 245), outline=None)
    # Rosy cheek.
    p.ellipse((286, 566, 352, 612), (226, 140, 120), outline=None)


def harness(p):
    # Chest strap properly on: red band around the shoulder, gold bells.
    band = []
    for i in range(41):
        t = i / 40
        ang = math.radians(-72 + 196 * t)
        band.append((492 + 96 * math.cos(ang), 676 + 148 * math.sin(ang)))
    p.line(band, fill=RED_DARK, width=34)
    p.line(band, fill=RED, width=24)
    for t in (0.16, 0.34, 0.52, 0.70, 0.88):
        ang = math.radians(-72 + 196 * t)
        x = 492 + 96 * math.cos(ang)
        y = 676 + 148 * math.sin(ang)
        p.circle(x, y, 17, GOLD)
        p.line([(x - 9, y + 7), (x + 9, y + 7)], width=4)
    # The other strap slipped down around the stretched front leg,
    # its loose end and buckle lying in the snow.
    p.line([(560, 742), (592, 826)], fill=RED_DARK, width=36)
    p.line([(560, 742), (592, 826)], fill=RED, width=26)
    p.curve((592, 820), (640, 892), (724, 884), fill=RED_DARK, width=30)
    p.curve((592, 820), (640, 892), (724, 884), fill=RED, width=20)
    p.rrect((716, 856, 782, 916), 10, None, outline=GOLD, width=13)
    p.line([(749, 862), (749, 910)], fill=GOLD, width=9)


def dream_bubble(p):
    # Bubbles rising from the sleeper's head...
    for cx, cy, r in ((368, 408, 16), (404, 362, 24), (448, 308, 34)):
        p.circle(cx, cy, r, (214, 236, 252), outline=(150, 190, 230),
                 width=5)
    # ...into a dream of one perfect carrot.
    p.ellipse((452, 128, 716, 332), (226, 242, 253),
              outline=(150, 190, 230), width=7)
    p.polygon([(520, 196), (648, 196), (584, 306)], (240, 128, 40))
    for y, wdt in ((222, 34), (250, 24), (274, 15)):
        p.line([(584 - wdt, y), (584 + wdt, y)], fill=(196, 92, 26),
               width=6)
    for dx, dy in ((-38, -52), (0, -66), (38, -52)):
        p.line([(584, 196), (584 + dx, 196 + dy)], fill=GREEN, width=13)
    p.circle(516, 176, 12, (255, 255, 255), outline=None)


def sleigh_and_santa(p):
    # Slack rein sagging from the sleigh to the chest strap.
    p.curve((706, 624), (624, 716), (540, 612), fill=(92, 58, 34),
            width=9)
    # Sack of presents behind Santa.
    p.ellipse((828, 428, 992, 634), GREEN_DARK)
    p.polygon([(876, 448), (944, 448), (910, 384)], GREEN)
    p.rrect((896, 486, 970, 558), 8, GOLD)
    p.d.rectangle(box((925, 486, 943, 558)), fill=RED)
    # Santa sits high in the sleigh: coat, beard, arms crossed.
    p.ellipse((694, 462, 888, 692), RED)
    p.d.rectangle(box((781, 500, 801, 680)), fill=(250, 248, 244))
    p.circle(791, 408, 64, (246, 196, 160))
    p.ellipse((720, 424, 862, 548), (250, 248, 244))  # beard
    p.circle(791, 442, 16, (238, 150, 128))           # nose
    # Crossed arms over the coat, clear of the sleigh rim.
    p.line([(716, 540), (864, 612)], fill=RED_DARK, width=40)
    p.line([(864, 540), (716, 612)], fill=RED, width=40)
    p.circle(716, 612, 19, (250, 248, 244))
    p.circle(864, 612, 19, (250, 248, 244))
    # Grumpy brows, side-eye toward the reindeer.
    p.line([(734, 388), (776, 404)], width=11)
    p.line([(848, 388), (806, 404)], width=11)
    p.circle(754, 418, 8, INK, outline=None)
    p.circle(828, 418, 8, INK, outline=None)
    # Hat with floppy tip and pompom.
    p.polygon([(722, 374), (862, 374), (826, 272), (890, 292),
               (876, 356)], RED)
    p.rrect((714, 358, 870, 396), 18, (250, 248, 244))
    p.circle(882, 362, 24, (250, 248, 244))
    # Leg stretched out, boot tapping impatiently (motion arcs).
    p.line([(738, 616), (656, 644)], fill=RED_DARK, width=36)
    p.polygon([(620, 616), (668, 632), (664, 690), (598, 690),
               (598, 652), (626, 642)], INK)
    for r in (34, 54):
        p.arc((630 - r, 666 - r, 630 + r, 666 + r), 180, 300,
              fill=(120, 160, 210), width=7)
    # Sleigh body over Santa's lap, gold trim, curled runner.
    p.polygon([(688, 636), (986, 636), (946, 736), (736, 736),
               (700, 688)], RED)
    p.line([(688, 636), (986, 636)], fill=GOLD, width=14)
    p.circle(700, 630, 26, GOLD)
    p.line([(760, 736), (748, 792)], fill=(92, 58, 34), width=14)
    p.line([(910, 736), (922, 792)], fill=(92, 58, 34), width=14)
    p.curve((700, 812), (820, 842), (966, 800), fill=GOLD, width=13)
    p.arc((918, 736, 996, 814), 270, 90, fill=GOLD, width=13)


def alarm_clock(p):
    """Alarm clock in the snow, both hands straight up: midnight."""
    cx, cy, r = 306, 902, 60
    p.line([(cx - 34, cy + 48), (cx - 52, cy + 86)], width=11)
    p.line([(cx + 34, cy + 48), (cx + 52, cy + 86)], width=11)
    p.circle(cx - 52, cy - 58, 24, GOLD)
    p.circle(cx + 52, cy - 58, 24, GOLD)
    p.line([(cx - 40, cy - 42), (cx - 24, cy - 24)], width=9)
    p.line([(cx + 40, cy - 42), (cx + 24, cy - 24)], width=9)
    p.circle(cx, cy, r, (252, 250, 244), outline=RED, width=13)
    for ang in (0, 90, 180, 270):  # plain dots, no numerals
        x = cx + (r - 16) * math.sin(math.radians(ang))
        y = cy - (r - 16) * math.cos(math.radians(ang))
        p.circle(x, y, 6, INK, outline=None)
    p.line([(cx, cy), (cx, cy - 42)], width=10)  # minute hand
    p.line([(cx, cy), (cx, cy - 30)], fill=RED, width=12)  # hour hand
    p.circle(cx, cy, 9, RED, outline=None)
    # Ringing motion arcs.
    for rr in (86, 108):
        p.arc((cx - rr, cy - rr, cx + rr, cy + rr), 205, 255,
              fill=(120, 160, 210), width=7)
        p.arc((cx - rr, cy - rr, cx + rr, cy + rr), 285, 335,
              fill=(120, 160, 210), width=7)


def snowfall(p):
    rng = random.Random(1225)
    for _ in range(90):
        x, y = rng.uniform(6, 1018), rng.uniform(6, 980)
        p.circle(x, y, rng.uniform(2.5, 6), (255, 255, 255),
                 outline=None)


def main():
    img = Image.new("RGB", (W * S, H * S), SKY_TOP)
    p = Pen(ImageDraw.Draw(img))
    background(p)
    dream_bubble(p)
    gift_pillow(p)
    reindeer(p)
    harness(p)
    sleigh_and_santa(p)
    alarm_clock(p)
    snowfall(p)
    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()

