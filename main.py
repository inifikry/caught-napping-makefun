#!/usr/bin/env python3
"""Wordless picture: Santa's reindeer caught napping, harness half on.

The gag is staged in three beats, readable without any text: the chest
strap is on and belled, but the other strap has slipped down around the
stretched-out front leg with its buckle trailing in the snow, so the
reindeer fell asleep mid-harnessing; the alarm clock already shows
midnight, so the shift should have started; and Santa waits in the loaded
sleigh, arms crossed and boot tapping, while the reins sag slack and the
reindeer dreams of a carrot instead.

Draws a 1024x1024 PNG to /output/entry.png with Pillow only.
Rendered at 3x supersampling, then downscaled for clean edges.
Deterministic: fixed star field, no randomness, no network, no text.
"""
import math
import os

from PIL import Image, ImageDraw

S = 3                      # supersampling factor
W = 1024                   # final size
OUT = "/output/entry.png"

# Palette
INK = (58, 36, 48)         # warm dark outline
SKY_TOP = (18, 27, 74)
SKY_BOT = (54, 92, 140)
MOON = (250, 238, 190)
SNOW = (238, 246, 255)
SNOW_SH = (186, 211, 240)
PINE = (24, 66, 72)
PINE_D = (16, 48, 58)
BROWN = (146, 92, 58)
BROWN_D = (112, 66, 40)
CREAM = (240, 214, 178)
MUZZLE = (226, 186, 146)
ANTLER = (96, 62, 42)
RED = (199, 40, 48)
RED_D = (150, 26, 38)
GOLD = (246, 190, 74)
GREEN = (38, 128, 92)
TEAL = (36, 138, 150)
WHITE = (255, 255, 255)
SKIN = (246, 196, 160)
NOSE = (232, 48, 58)


def p(x, y):
    return (x * S, y * S)


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def ellipse(d, box, fill, outline=None, width=0):
    d.ellipse([box[0] * S, box[1] * S, box[2] * S, box[3] * S],
              fill=fill, outline=outline, width=width * S)


def circle(d, cx, cy, r, fill, outline=None, width=0):
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill, outline, width)


def polygon(d, seq, fill, outline=None, width=0):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=width * S, joint="curve")


def line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=max(1, int(round(width * S))), joint="curve")
    for x, y in (seq[0], seq[-1]):
        circle(d, x, y, width / 2, fill)


def bez(p0, p1, p2, n=40):
    """Sample a quadratic bezier curve."""
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        out.append((x, y))
    return out


def bez3(p0, p1, p2, p3, n=48):
    """Sample a cubic bezier curve."""
    out = []
    for i in range(n + 1):
        t = i / n
        x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0]
             + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0])
        y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1]
             + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
        out.append((x, y))
    return out


def rot_ellipse(img, cx, cy, rx, ry, angle, fill, outline=None, width=0):
    """Ellipse rotated by angle degrees (counter-clockwise on screen)."""
    pad = int(max(rx, ry) + width + 4)
    layer = Image.new("RGBA", (pad * 2 * S, pad * 2 * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([(pad - rx) * S, (pad - ry) * S, (pad + rx) * S, (pad + ry) * S],
               fill=fill + (255,),
               outline=(outline + (255,)) if outline else None,
               width=width * S)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.alpha_composite(layer, (int((cx - pad) * S), int((cy - pad) * S)))


def background(img, d):
    # Night sky gradient
    for y in range(W * S):
        t = y / (W * S)
        col = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        d.line([(0, y), (W * S, y)], fill=col)
    # Stars (fixed hand-scattered field)
    stars = [(60, 60), (210, 44), (330, 92), (452, 52), (560, 110),
             (660, 46), (770, 96), (880, 40), (960, 120), (150, 250),
             (300, 210), (500, 190), (620, 240), (730, 180), (920, 250),
             (40, 380), (990, 360), (410, 300), (80, 160), (840, 170)]
    for i, (x, y) in enumerate(stars):
        r = 4 if i % 3 else 6
        circle(d, x, y, r, (255, 246, 210))
        line(d, [(x - r * 2.4, y), (x + r * 2.4, y)], (255, 246, 210), 2)
        line(d, [(x, y - r * 2.4), (x, y + r * 2.4)], (255, 246, 210), 2)
    # Crescent moon with soft glow, top left
    for r, a in ((96, 14), (82, 22)):
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([(132 - r) * S, (128 - r) * S, (132 + r) * S, (128 + r) * S],
                   fill=(250, 238, 190, a))
        img.alpha_composite(glow)
    circle(d, 132, 128, 66, MOON, INK, 5)
    circle(d, 162, 108, 56, (27, 39, 91))     # bite for the crescent
    circle(d, 108, 158, 9, (232, 214, 160))
    circle(d, 96, 118, 6, (232, 214, 160))
    # Distant pines along the horizon
    for x, h, wdt in [(36, 210, 74), (116, 150, 58), (196, 190, 66),
                      (880, 180, 64), (962, 230, 80), (806, 130, 52)]:
        base = 668
        for k in range(3):
            tw = wdt * (1 - 0.24 * k)
            ty = base - h * (0.42 + 0.29 * k)
            polygon(d, [(x - tw / 2, base - h * 0.29 * k),
                        (x + tw / 2, base - h * 0.29 * k), (x, ty)],
                    PINE if k % 2 else PINE_D)
        d.rectangle([ (x - 7) * S, (base - 6) * S, (x + 7) * S, (base + 22) * S],
                    fill=ANTLER)
    # Snow hills
    ellipse(d, (-260, 560, 620, 900), (214, 231, 250))
    ellipse(d, (420, 590, 1300, 940), (226, 239, 252))
    ellipse(d, (-200, 680, 1240, 1180), SNOW)
    # Sparkle drifts
    for x, y in [(120, 900), (880, 940), (700, 880), (300, 960), (960, 820)]:
        ellipse(d, (x - 70, y - 12, x + 70, y + 12), SNOW_SH)


def sleigh_and_santa(img, d):
    """Red sleigh waiting at right; Santa sits in it, arms crossed, tapping."""
    # Shadow
    ellipse(d, (612, 618, 982, 664), SNOW_SH)
    # Gift sack behind Santa
    ellipse(d, (838, 330, 968, 512), GREEN, INK, 6)
    ellipse(d, (862, 356, 944, 470), (52, 150, 110))
    polygon(d, [(884, 344), (922, 344), (908, 306), (896, 306)], GREEN, INK, 5)
    # A gift poking out of the sack
    d.rectangle([892 * S, 292 * S, 952 * S, 344 * S], fill=TEAL, outline=INK, width=5 * S)
    line(d, [(922, 292), (922, 344)], GOLD, 9)
    line(d, [(892, 318), (952, 318)], GOLD, 9)
    # Sleigh body: boat hull with curled prow at left
    hull = bez3((636, 470), (700, 560), (880, 566), (958, 486), 40)
    hull += bez3((958, 486), (940, 440), (880, 428), (820, 432), 20)
    hull += [(700, 440)]
    hull += bez3((700, 440), (648, 442), (624, 452), (636, 470), 16)
    polygon(d, hull, RED, INK, 7)
    # Gold trim along the hull top edge
    trim = bez3((648, 458), (760, 446), (900, 442), (950, 478), 40)
    line(d, trim, GOLD, 10)
    # Curled prow scroll
    circle(d, 640, 452, 26, RED, INK, 6)
    circle(d, 640, 452, 12, GOLD, INK, 4)
    # Gold swirl painted on the hull side
    swirl = [(700 + (26 - 0.32 * v) * math.cos(math.radians(v)),
              502 + (26 - 0.32 * v) * math.sin(math.radians(v)))
             for v in range(0, 300, 10)]
    line(d, swirl, GOLD, 7)
    # Runner: gold ski with upturned front, on two struts bolted to the hull
    line(d, [(706, 540), (712, 606)], INK, 16)
    line(d, [(706, 540), (712, 606)], GOLD, 10)
    line(d, [(884, 540), (890, 606)], INK, 16)
    line(d, [(884, 540), (890, 606)], GOLD, 10)
    runner = bez3((616, 566), (640, 606), (700, 612), (800, 612), 30)
    runner += [(952, 612)]
    line(d, runner, GOLD, 13)
    line(d, runner, INK, 3)
    # --- Santa, waiting: arms crossed, one boot tapping ---
    # Seat back rising behind Santa
    ellipse(d, (716, 372, 792, 500), RED_D, INK, 6)
    ellipse(d, (730, 388, 778, 486), (128, 22, 34))
    # Coat body, seated above the hull line
    rot_ellipse(img, 796, 438, 56, 68, 0, RED, INK, 6)
    line(d, [(796, 392), (796, 492)], WHITE, 13)          # fur front
    d.rectangle([752 * S, 476 * S, 840 * S, 500 * S], fill=INK)   # belt
    d.rectangle([782 * S, 478 * S, 810 * S, 498 * S], outline=GOLD, width=6 * S)
    # Crossed arms low over the belly (outlined sleeves, mitten hands)
    line(d, bez((748, 424), (796, 458), (838, 442), 24), INK, 36)
    line(d, bez((748, 424), (796, 458), (838, 442), 24), RED_D, 28)
    line(d, bez((844, 420), (796, 464), (756, 450), 24), INK, 36)
    line(d, bez((844, 420), (796, 464), (756, 450), 24), RED, 28)
    circle(d, 838, 442, 16, WHITE, INK, 5)
    circle(d, 756, 450, 16, WHITE, INK, 5)
    # Head, beard, hat
    circle(d, 796, 352, 44, SKIN, INK, 6)
    beard = bez3((758, 356), (762, 430), (782, 448), (796, 452), 24)
    beard += bez3((796, 452), (812, 448), (830, 430), (834, 356), 24)
    beard += bez3((834, 356), (818, 386), (774, 386), (758, 356), 24)
    polygon(d, beard, WHITE, INK, 5)
    circle(d, 780, 348, 5, INK)                            # eyes: sideways glare
    circle(d, 812, 348, 5, INK)
    line(d, [(766, 332), (790, 340)], WHITE, 9)            # grumpy brows
    line(d, [(826, 332), (802, 340)], WHITE, 9)
    circle(d, 796, 366, 9, (240, 150, 140), INK, 3)        # nose
    ellipse(d, (744, 296, 848, 330), WHITE, INK, 5)         # hat brim
    hat = bez3((752, 306), (770, 246), (842, 240), (864, 292), 30)
    hat += bez3((864, 292), (884, 322), (878, 348), (862, 356), 16)
    hat += [(848, 312), (752, 306)]
    polygon(d, hat, RED, INK, 6)
    circle(d, 860, 362, 17, WHITE, INK, 5)                 # pompom
    # Tapping boot poking over the hull side + motion arcs
    line(d, [(832, 500), (872, 532)], INK, 32)
    line(d, [(832, 500), (872, 532)], RED_D, 24)
    ellipse(d, (850, 506, 886, 540), WHITE, INK, 4)        # fur cuff
    polygon(d, [(868, 518), (916, 524), (924, 554), (872, 556)], INK, INK, 4)
    for r in (22, 40):
        arc = [(920 + r * math.cos(a), 566 + r * math.sin(a))
               for a in [math.radians(v) for v in range(-64, 26, 6)]]
        line(d, arc, (90, 125, 175), 7)


def reins(d):
    """Slack reins: from the sleigh prow they sag in a deep curve across
    the reindeer's flank to its chest strap. Nobody holds them taut."""
    for dy in (0, 22):
        sag = bez3((646, 472 + dy), (560, 612 + dy), (470, 640 + dy),
                   (398, 596 + dy), 48)
        line(d, sag, INK, 11)
        line(d, sag, (140, 92, 58), 7)
    circle(d, 398, 596, 12, GOLD, INK, 4)      # rein ring on the chest strap


def antler(d, base, tip, bend, col):
    """One branching antler: main beam plus three tines."""
    beam = bez(base, bend, tip, 32)
    for i in range(0, 32, 4):
        wdt = 17 - 10 * i / 32
        line(d, beam[i:i + 5], col, wdt)
    bx, by = base
    tx, ty = tip
    for t, ln, ang in ((0.30, 74, -0.9), (0.55, 88, -0.55), (0.80, 66, -0.25)):
        x = bx + (tx - bx) * t + (bend[0] - (bx + tx) / 2) * 0.4
        y = by + (ty - by) * t
        end = (x + ln * math.sin(ang) * -1, y - ln * math.cos(ang))
        mid = (x + (end[0] - x) * 0.5 - 8, y + (end[1] - y) * 0.5)
        line(d, bez((x, y), mid, end, 16), col, 11)


def reindeer(img, d):
    """The star: fast asleep, head on a gift box, harness half on."""
    # Ground shadow
    ellipse(d, (120, 812, 760, 896), SNOW_SH)
    # Gift box used as a pillow (squashed under the head)
    d.rectangle([118 * S, 764 * S, 338 * S, 872 * S], fill=TEAL, outline=INK, width=7 * S)
    d.rectangle([104 * S, 744 * S, 352 * S, 786 * S], fill=(52, 160, 172), outline=INK, width=7 * S)
    line(d, [(228, 744), (228, 872)], GOLD, 16)
    line(d, [(118, 822), (338, 822)], GOLD, 12)
    # Tail: fluffy white puff at the rear
    for cx, cy, r in ((700, 652, 32), (722, 682, 26), (684, 688, 24)):
        circle(d, cx, cy, r, WHITE, INK, 5)
    # Body and cream belly
    rot_ellipse(img, 478, 692, 238, 142, 6, BROWN, INK, 7)
    rot_ellipse(img, 500, 762, 152, 68, 6, CREAM)
    # Spots on the flank
    for cx, cy, r in ((560, 630, 15), (616, 668, 12), (520, 668, 10)):
        circle(d, cx, cy, r, (196, 142, 96))
    # Folded hind leg with dark hoof
    rot_ellipse(img, 598, 766, 100, 50, -16, BROWN_D, INK, 6)
    rot_ellipse(img, 682, 796, 34, 24, -16, INK)
    # Neck sloping down to the pillow
    polygon(d, [(392, 580), (300, 612), (238, 724), (318, 806), (420, 800)],
            BROWN, INK, 7)
    # Front leg stretched out along the snow, hoof through the loose strap
    rot_ellipse(img, 316, 852, 138, 34, 10, BROWN, INK, 6)
    rot_ellipse(img, 196, 880, 38, 26, 10, INK)
    line(d, [(182, 862), (190, 896)], SNOW, 5)               # hoof split
    # Tucked second front leg
    rot_ellipse(img, 392, 838, 74, 28, -6, BROWN_D, INK, 6)
    rot_ellipse(img, 326, 848, 28, 20, -6, INK)
    # --- Harness, half on ---
    # Chest strap: properly on, with gold bells
    strap = bez((398, 566), (356, 692), (392, 824), 40)
    line(d, strap, INK, 46)
    line(d, strap, RED, 36)
    for i in (6, 14, 22, 30):
        x, y = strap[i]
        circle(d, x, y, 15, GOLD, INK, 4)
        line(d, [(x - 8, y + 6), (x + 8, y + 6)], INK, 4)
    # Collar strap around the neck
    collar = bez((330, 600), (292, 690), (330, 786), 32)
    line(d, collar, INK, 38)
    line(d, collar, RED_D, 28)
    circle(d, 306, 700, 16, GOLD, INK, 4)
    # The other strap: slipped right off, draped round the stretched leg
    ellipse(d, (206, 830, 306, 898), None, INK, 26)
    ellipse(d, (206, 830, 306, 898), None, RED, 17)
    circle(d, 256, 900, 14, GOLD, INK, 4)                    # its bell, in the snow
    # Trailing strap end lying in the snow with a buckle
    trail = bez3((392, 820), (470, 872), (540, 856), (596, 888), 36)
    line(d, trail, INK, 26)
    line(d, trail, RED, 17)
    d.rectangle([588 * S, 872 * S, 626 * S, 904 * S], outline=GOLD, width=8 * S)
    # --- Head, resting sideways on the gift ---
    antler(d, (268, 618), (252, 446), (222, 528), (74, 48, 34))   # far antler
    # Ear flopped down
    rot_ellipse(img, 348, 632, 50, 21, -38, BROWN_D, INK, 6)
    rot_ellipse(img, 350, 634, 32, 11, -38, (240, 170, 170))
    rot_ellipse(img, 248, 706, 120, 84, 18, BROWN, INK, 7)        # skull
    rot_ellipse(img, 156, 748, 64, 47, 18, MUZZLE, INK, 6)        # muzzle
    antler(d, (308, 622), (368, 428), (300, 512), ANTLER)         # near antler
    # Glowing red nose, dimmed like a night-light
    for r, a in ((58, 34), (44, 52)):
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([(104 - r) * S, (776 - r) * S, (104 + r) * S, (776 + r) * S],
                   fill=(255, 90, 90, a))
        img.alpha_composite(glow)
    circle(d, 104, 776, 31, NOSE, INK, 6)
    circle(d, 93, 764, 9, (255, 170, 170))                        # shine
    # Closed eye: a happy downward curve, plus lashes
    eye = bez((208, 690), (234, 712), (262, 690), 24)
    line(d, eye, INK, 8)
    for x, y, dx, dy in ((214, 698, -8, 12), (236, 706, -2, 14), (256, 698, 7, 12)):
        line(d, [(x, y), (x + dx, y + dy)], INK, 6)
    # Contented smile and blush
    line(d, bez((150, 796), (176, 812), (204, 800), 20), INK, 7)
    ellipse(d, (196, 730, 248, 758), (244, 166, 150))
    # A drool drop escaping the smile
    drop = bez3((196, 806), (186, 830), (192, 848), (200, 852), 16)
    drop += bez3((200, 852), (210, 848), (212, 828), (204, 806), 16)
    polygon(d, drop, (150, 205, 245), INK, 4)
    # Snore puffs drifting from the muzzle
    for cx, cy, r in ((72, 720, 12), (54, 684, 17), (44, 640, 22)):
        circle(d, cx, cy, r, (225, 240, 255), (150, 180, 215), 4)


def dream_bubble(d):
    """Sleep, wordlessly: rising bubbles, a carrot in the big one."""
    circle(d, 356, 544, 14, (240, 248, 255), INK, 5)
    circle(d, 404, 490, 22, (240, 248, 255), INK, 5)
    circle(d, 478, 412, 86, (240, 248, 255), INK, 6)
    # The carrot of its dreams
    polygon(d, [(438, 386), (502, 372), (452, 478)], (244, 130, 44), INK, 6)
    line(d, [(452, 414), (482, 406)], (196, 92, 30), 6)
    line(d, [(452, 442), (472, 436)], (196, 92, 30), 6)
    for dx, dy in ((-26, -44), (0, -56), (28, -42)):
        line(d, bez((470, 380), (470 + dx * 0.6, 380 + dy * 0.6),
                    (470 + dx, 380 + dy), 14), GREEN, 11)


def alarm_clock(d):
    """Alarm clock in the snow, hands at midnight: the shift has started."""
    cx, cy, r = 700, 908, 52
    ellipse(d, (cx - 66, cy + 40, cx + 66, cy + 62), SNOW_SH)
    line(d, [(cx - 30, cy + 42), (cx - 44, cy + 66)], INK, 9)   # feet
    line(d, [(cx + 30, cy + 42), (cx + 44, cy + 66)], INK, 9)
    circle(d, cx - 44, cy - 48, 20, GOLD, INK, 5)               # bells
    circle(d, cx + 44, cy - 48, 20, GOLD, INK, 5)
    line(d, [(cx - 34, cy - 34), (cx - 44, cy - 46)], INK, 7)
    line(d, [(cx + 34, cy - 34), (cx + 44, cy - 46)], INK, 7)
    circle(d, cx, cy, r, RED, INK, 6)
    circle(d, cx, cy, r - 13, WHITE, INK, 4)
    for k in range(12):                                          # ticks, no numerals
        a = k * math.pi / 6
        r1 = r - 24 if k % 3 else r - 30
        line(d, [(cx + r1 * math.sin(a), cy - r1 * math.cos(a)),
                 (cx + (r - 17) * math.sin(a), cy - (r - 17) * math.cos(a))], INK, 5)
    # Both hands straight up together: midnight exactly, no ambiguity,
    # so the joke lands at a glance -- the shift has already started.
    line(d, [(cx, cy), (cx, cy - 32)], INK, 8)                   # minute hand
    line(d, [(cx, cy), (cx, cy - 23)], INK, 10)                  # hour hand, shorter
    circle(d, cx, cy, 7, RED, INK, 3)


def snowfall(d):
    flakes = [(90, 470), (250, 330), (560, 300), (700, 360), (940, 430),
              (160, 560), (600, 520), (60, 640), (980, 660), (430, 180)]
    for x, y in flakes:
        circle(d, x, y, 7, WHITE)
        circle(d, x + 26, y + 34, 5, WHITE)


def main():
    img = Image.new("RGBA", (W * S, W * S), SKY_TOP + (255,))
    d = ImageDraw.Draw(img)
    background(img, d)
    sleigh_and_santa(img, d)
    reindeer(img, d)
    reins(d)
    alarm_clock(d)
    dream_bubble(d)
    snowfall(d)
    final = img.convert("RGB").resize((W, W), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    final.save(OUT, "PNG", optimize=True)


if __name__ == "__main__":
    main()
