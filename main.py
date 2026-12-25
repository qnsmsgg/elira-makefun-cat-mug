"""Programmatic wordless comedy: a cat who clearly did NOT knock over that mug.

Story in one glance (no text anywhere):
  halo tilted, eyes looking away, one paw raised and dripping coffee,
  a paw-print trail leads from the tipped mug straight to the cat.
Rendered at 2x and downscaled for clean anti-aliased edges.
Output: /output/entry.png  (1024x1024)
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
random.seed(20261225)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


# palette ---------------------------------------------------------------
CREAM = (247, 233, 205)
WALL_T, WALL_B = (243, 226, 194), (232, 205, 168)
FLOOR_T, FLOOR_B = (198, 152, 108), (168, 118, 78)
WOOD_D = (146, 102, 66)
CAT = (248, 170, 82)
CAT_L = (255, 199, 120)
CAT_D = (198, 112, 48)
BELLY = (255, 231, 199)
PINK = (255, 168, 176)
COFFEE = (104, 60, 32)
COFFEE_D = (78, 42, 22)
COFFEE_L = (146, 92, 52)
TEAL = (43, 138, 168)
TEAL_D = (26, 96, 124)
GOLD = (255, 201, 64)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, y0, y1, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(sc(y0), sc(y1)):
        t = (y - sc(y0)) / max(1, sc(y1) - sc(y0))
        d.line([0, y, W, y], fill=lerp(top, bottom, t))


def blob(d, cx, cy, rx, ry, wobble, fill, seed=1):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    seq = []
    for i in range(72):
        a = i / 72 * 2 * math.pi
        r = 1 + wobble * (0.5 * math.sin(3 * a + ph[0])
                          + 0.3 * math.sin(5 * a + ph[1])
                          + 0.2 * math.sin(8 * a + ph[2]))
        seq.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d.polygon(pts(seq), fill=fill)
    return seq


def paw_print(d, x, y, s, angle, alpha):
    """One coffee paw print, rotated by angle (radians)."""
    ca, sa = math.cos(angle), math.sin(angle)

    def tr(dx, dy):
        return (x + (dx * ca - dy * sa) * s, y + (dx * sa + dy * ca) * s)

    for dx, dy, rx, ry in [(0, 6, 17, 13), (-20, -10, 7.5, 10),
                           (-7, -17, 7.5, 10), (7, -17, 7.5, 10),
                           (20, -10, 7.5, 10)]:
        cx, cy = tr(dx, dy)
        d.ellipse(box(cx - rx * s, cy - ry * s, cx + rx * s, cy + ry * s),
                  fill=COFFEE_D + (alpha,))


def droplet(d, x, y, r, fill=COFFEE):
    d.polygon(pts([(x, y - r * 1.7), (x - r * 0.85, y + r * 0.4),
                   (x + r * 0.85, y + r * 0.4)]), fill=fill)
    d.ellipse(box(x - r, y - r * 0.55, x + r, y + r * 1.05), fill=fill)
    d.ellipse(box(x - r * 0.45, y - r * 0.1, x - r * 0.05, y + r * 0.5),
              fill=(255, 235, 210, 170))


# background ------------------------------------------------------------
img = Image.new("RGB", (W, H), CREAM)
vgrad(img, 0, 688, WALL_T, WALL_B)
vgrad(img, 688, 1024, FLOOR_T, FLOOR_B)
d = ImageDraw.Draw(img, "RGBA")

# floor planks in perspective + baseboard
for i, x in enumerate(range(-160, 1200, 150)):
    d.line(pts([(x, 1024), (x + 130, 688)]), fill=WOOD_D + (90,), width=sc(4))
for y in (760, 852, 958):
    d.line(pts([(0, y), (1024, y)]), fill=WOOD_D + (55,), width=sc(3))
d.rectangle(box(0, 664, 1024, 692), fill=(214, 182, 140))
d.line(pts([(0, 664), (1024, 664)]), fill=WOOD_D, width=sc(4))

# window, curtains, sun
d.rounded_rectangle(box(56, 54, 356, 430), sc(26), fill=(196, 226, 232),
                    outline=(146, 106, 72), width=sc(13))
for x0, x1 in [(56, 206), (206, 356)]:
    for y0, y1 in [(54, 242), (242, 430)]:
        d.rectangle(box(x0 + 8, y0 + 8, x1 - 8, y1 - 8),
                    fill=lerp((214, 238, 240), (176, 216, 228), (y0 - 54) / 376))
d.ellipse(box(102, 96, 190, 184), fill=(255, 226, 128))
d.ellipse(box(88, 82, 204, 198), outline=(255, 236, 160, 120), width=sc(10))
d.line(pts([(206, 54), (206, 430)]), fill=(146, 106, 72), width=sc(9))
d.line(pts([(56, 242), (356, 242)]), fill=(146, 106, 72), width=sc(9))
for cx in (66, 346):  # curtains
    seq = [(cx, 44)]
    for i in range(9):
        seq.append((cx + (26 if cx < 200 else -26) * math.sin(i / 8 * math.pi),
                    44 + i * 50))
    seq.append((cx, 444))
    d.polygon(pts(seq), fill=(238, 150, 140, 235))
d.rounded_rectangle(box(40, 428, 372, 452), sc(10), fill=(176, 132, 92))

# sunbeam across the scene (the interrogation spotlight)
beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(beam)
bd.polygon(pts([(120, 430), (356, 430), (880, 1024), (300, 1024)]),
           fill=(255, 240, 190, 52))
img.paste(Image.alpha_composite(img.convert("RGBA"), beam).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# picture frame with a fish (no text), slightly crooked from the incident
frame = Image.new("RGBA", (sc(240), sc(200)), (0, 0, 0, 0))
fd = ImageDraw.Draw(frame)
fd.rounded_rectangle(box(6, 6, 234, 194), sc(12), fill=(250, 244, 226),
                     outline=(146, 106, 72), width=sc(11))
fd.ellipse(box(52, 72, 168, 132), fill=(120, 190, 205))
fd.polygon(pts([(162, 102), (206, 72), (206, 132)]), fill=(90, 165, 185))
fd.ellipse(box(74, 92, 90, 108), fill=(40, 50, 60))
for bx, by, br in [(66, 58, 7), (50, 42, 5), (86, 38, 4)]:
    fd.ellipse(box(bx - br, by - br, bx + br, by + br),
               outline=(140, 190, 205), width=sc(3))
img.paste(frame.rotate(4, resample=Image.BICUBIC, expand=True),
          (sc(742), sc(84)),
          frame.rotate(4, resample=Image.BICUBIC, expand=True))
d = ImageDraw.Draw(img, "RGBA")

# rug
d.ellipse(box(66, 742, 982, 1002), fill=(158, 186, 160),
          outline=(118, 152, 122), width=sc(6))
d.ellipse(box(128, 776, 920, 968), outline=(226, 206, 166), width=sc(9))
d.ellipse(box(196, 806, 852, 938), outline=(190, 205, 176), width=sc(5))

# soft shadows
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse(box(180, 850, 600, 952), fill=(70, 45, 25, 95))     # cat
sd.ellipse(box(600, 842, 986, 962), fill=(70, 45, 25, 85))     # mug
img.paste(Image.alpha_composite(
    img.convert("RGBA"),
    shadow.filter(ImageFilter.GaussianBlur(sc(14)))).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# coffee puddle: irregular blob + satellite splashes + glossy highlight
blob(d, 792, 900, 218, 62, 0.16, COFFEE + (242,), seed=7)
blob(d, 640, 922, 118, 34, 0.2, COFFEE + (235,), seed=11)
blob(d, 905, 848, 84, 26, 0.2, COFFEE + (230,), seed=13)
d.arc(box(640, 856, 940, 946), start=195, end=320,
      fill=COFFEE_L + (160,), width=sc(7))
for x, y, r in [(566, 876, 13), (978, 902, 11), (936, 796, 9),
                (612, 820, 8), (700, 962, 10), (986, 846, 7)]:
    d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=COFFEE)

# THE EVIDENCE: paw-print trail from mug to cat, fading as it arrives
trail = [(660, 946, 1.05, 240), (586, 922, 1.0, 225), (516, 950, 0.95, 205),
         (448, 926, 0.9, 185), (388, 952, 0.85, 160)]
for i, (x, y, s, a) in enumerate(trail):
    paw_print(d, x, y, s, angle=-0.35 if i % 2 else 0.3, alpha=a)

# cat tail, tip dipped in coffee (more evidence)
d.arc(box(128, 726, 520, 986), start=285, end=150, fill=CAT, width=sc(52))
d.arc(box(142, 740, 506, 972), start=285, end=150,
      fill=CAT_D + (120,), width=sc(3))
for i in range(5):
    x = 176 + i * 58
    d.line(pts([(x, 940), (x + 26, 894)]), fill=CAT_D, width=sc(11))
blob(d, 486, 918, 34, 16, 0.25, COFFEE + (220,), seed=3)  # coffee on tail tip

# body
d.ellipse(box(222, 500, 578, 912), fill=CAT, outline=CAT_D, width=sc(5))
d.ellipse(box(306, 622, 498, 892), fill=BELLY)
for y in (566, 618, 670):
    d.arc(box(252, y, 548, y + 96), start=198, end=342,
          fill=CAT_D + (190,), width=sc(10))
# chest fluff
for i in range(5):
    x = 356 + i * 24
    d.polygon(pts([(x, 600), (x + 22, 600), (x + 11, 640)]), fill=BELLY)

# left front leg, planted neatly (the "good" paw)
d.rounded_rectangle(box(318, 742, 390, 900), sc(34), fill=CAT,
                    outline=CAT_D, width=sc(4))
d.ellipse(box(306, 868, 402, 918), fill=BELLY, outline=CAT_D, width=sc(4))
for x in (338, 364):
    d.line(pts([(x, 880), (x, 906)]), fill=CAT_D, width=sc(4))

# right front leg RAISED beside the body, paw up, dripping coffee:
# caught in the act, yet the face insists otherwise. This is the gag.
arm = Image.new("RGBA", (sc(240), sc(380)), (0, 0, 0, 0))
ad = ImageDraw.Draw(arm)
ad.rounded_rectangle(box(78, 150, 162, 372), sc(40), fill=CAT,
                     outline=CAT_D, width=sc(4))
for y in (220, 272, 324):  # arm stripes
    ad.line(pts([(84, y), (156, y - 10)]), fill=CAT_D + (190,), width=sc(9))
ad.ellipse(box(52, 42, 188, 178), fill=BELLY, outline=CAT_D, width=sc(4))
ad.ellipse(box(94, 104, 146, 156), fill=PINK)  # main pad
for bx, by in [(66, 78), (96, 60), (130, 58), (160, 74)]:
    ad.ellipse(box(bx - 13, by - 15, bx + 13, by + 15), fill=PINK)
blob(ad, 120, 128, 30, 24, 0.3, COFFEE + (215,), seed=5)   # coffee on paw
blob(ad, 158, 82, 13, 11, 0.3, COFFEE + (200,), seed=6)
arm = arm.rotate(-24, resample=Image.BICUBIC, expand=True)
img.paste(arm, (sc(408), sc(428)), arm)
d = ImageDraw.Draw(img, "RGBA")
# drips falling from the raised paw
for x, y, r in [(612, 612, 13), (640, 680, 10), (600, 734, 8)]:
    droplet(d, x, y, r)
d.arc(box(552, 552, 680, 680), start=300, end=40,
      fill=COFFEE_L + (150,), width=sc(5))  # drip motion arc

# head on its own layer, tilted: maximum innocence
head = Image.new("RGBA", (sc(460), sc(460)), (0, 0, 0, 0))
hd = ImageDraw.Draw(head)
# ears, slightly folded back (guilty ears, innocent face)
hd.polygon(pts([(92, 168), (96, 26), (216, 108)]), fill=CAT, outline=CAT_D)
hd.polygon(pts([(368, 168), (364, 26), (244, 108)]), fill=CAT, outline=CAT_D)
hd.polygon(pts([(116, 142), (120, 66), (188, 116)]), fill=PINK)
hd.polygon(pts([(344, 142), (340, 66), (272, 116)]), fill=PINK)
hd.ellipse(box(52, 92, 408, 428), fill=CAT, outline=CAT_D, width=sc(5))
# cheek fluff
for sx in (58, 402):
    for i in range(3):
        y = 268 + i * 36
        hd.polygon(pts([(sx, y), (sx + (34 if sx < 200 else -34), y + 16),
                        (sx, y + 34)]), fill=CAT)
for x in (190, 230, 270):  # forehead stripes
    hd.line(pts([(x, 112), (x, 168)]), fill=CAT_D, width=sc(11))
hd.ellipse(box(140, 278, 322, 396), fill=(255, 238, 212))  # muzzle
# huge glossy eyes looking UP and AWAY from the mug
for cx in (152, 308):
    hd.ellipse(box(cx - 56, 196, cx + 56, 306), fill=(255, 255, 255),
               outline=(110, 68, 38), width=sc(4))
    hd.ellipse(box(cx - 46, 198, cx + 16, 282), fill=(62, 158, 96))
    hd.ellipse(box(cx - 46, 198, cx + 16, 282), outline=(34, 110, 64),
               width=sc(3))
    hd.ellipse(box(cx - 32, 214, cx - 2, 262), fill=(22, 22, 26))
    hd.ellipse(box(cx - 40, 204, cx - 18, 228), fill=(255, 255, 255))
    hd.ellipse(box(cx - 12, 252, cx + 2, 266), fill=(255, 255, 255, 210))
# raised, uneven brows
hd.arc(box(96, 162, 212, 222), start=195, end=335, fill=(140, 82, 40),
       width=sc(9))
hd.arc(box(252, 150, 368, 210), start=205, end=345, fill=(140, 82, 40),
       width=sc(9))
# nose + tiny trembling "o" mouth
hd.polygon(pts([(212, 306), (250, 306), (231, 330)]), fill=(236, 104, 126))
hd.ellipse(box(214, 340, 248, 374), outline=(146, 76, 56), width=sc(6))
hd.ellipse(box(222, 348, 240, 366), fill=(120, 60, 50, 120))
# blush + a coffee smudge on one cheek (evidence!)
hd.ellipse(box(84, 296, 162, 344), fill=(255, 158, 148, 150))
hd.ellipse(box(300, 296, 378, 344), fill=(255, 158, 148, 150))
blob(hd, 330, 356, 13, 8, 0.35, COFFEE + (170,), seed=9)
# whiskers, drooping slightly
for dy, droop in [(-16, 6), (0, 12), (16, 20)]:
    hd.line(pts([(150, 322 + dy), (24, 306 + dy + droop)]),
            fill=(116, 86, 66), width=sc(4))
    hd.line(pts([(312, 322 + dy), (438, 306 + dy + droop)]),
            fill=(116, 86, 66), width=sc(4))
# sweat drop of pure innocence
droplet(hd, 392, 150, 15, fill=(140, 205, 235, 235))
head = head.rotate(-7, resample=Image.BICUBIC, expand=True)
img.paste(head, (sc(168), sc(196)), head)
d = ImageDraw.Draw(img, "RGBA")

# halo, tilted and glowing: she is an angel, obviously
halo = Image.new("RGBA", (sc(320), sc(140)), (0, 0, 0, 0))
had = ImageDraw.Draw(halo)
had.ellipse(box(18, 34, 302, 106), outline=GOLD + (255,), width=sc(17))
had.ellipse(box(18, 34, 302, 106), outline=(255, 240, 170, 255), width=sc(6))
halo = halo.rotate(9, resample=Image.BICUBIC, expand=True)
glow = halo.filter(ImageFilter.GaussianBlur(sc(10)))
img.paste(glow, (sc(238), sc(104)), glow)
img.paste(halo, (sc(238), sc(104)), halo)
d = ImageDraw.Draw(img, "RGBA")
for x, y, r in [(262, 132, 7), (548, 108, 6), (516, 168, 5)]:  # sparkles
    d.polygon(pts([(x, y - r * 2), (x + r * 0.6, y - r * 0.6),
                   (x + r * 2, y), (x + r * 0.6, y + r * 0.6),
                   (x, y + r * 2), (x - r * 0.6, y + r * 0.6),
                   (x - r * 2, y), (x - r * 0.6, y - r * 0.6)]),
              fill=(255, 224, 120, 230))

# THE MUG: foreground, oversized, dramatically tipped, still pouring
mug = Image.new("RGBA", (sc(460), sc(380)), (0, 0, 0, 0))
md = ImageDraw.Draw(mug)
md.arc(box(268, 30, 452, 220), start=285, end=175, fill=TEAL_D, width=sc(34))
md.arc(box(268, 30, 452, 220), start=285, end=175,
       fill=(90, 180, 205, 160), width=sc(9))
body = [(96, 92), (352, 92), (330, 300), (118, 300)]
md.polygon(pts(body), fill=TEAL, outline=TEAL_D)
md.polygon(pts([(96, 92), (150, 92), (140, 300), (118, 300)]),
           fill=(110, 196, 222, 150))                       # glossy side
md.polygon(pts([(96, 196), (342, 196), (336, 238), (102, 238)]),
           fill=(255, 220, 120))                            # stripe
hx, hy = 224, 150                                            # heart emblem
md.ellipse(box(hx - 34, hy - 28, hx, hy + 10), fill=(255, 116, 138))
md.ellipse(box(hx, hy - 28, hx + 34, hy + 10), fill=(255, 116, 138))
md.polygon(pts([(hx - 32, hy + 2), (hx + 32, hy + 2), (hx, hy + 48)]),
           fill=(255, 116, 138))
md.ellipse(box(88, 62, 360, 122), fill=TEAL_D)               # rim
md.ellipse(box(104, 72, 344, 112), fill=COFFEE_D)            # coffee inside
md.arc(box(130, 76, 300, 108), start=190, end=320,
       fill=COFFEE_L, width=sc(6))
mug = mug.rotate(104, resample=Image.BICUBIC, expand=True)
img.paste(mug, (sc(548), sc(512)), mug)
d = ImageDraw.Draw(img, "RGBA")

# coffee stream arcing from mug mouth into the puddle + splash crown
stream = [(678 + 30 * math.sin(t / 70), 838 + t) for t in range(0, 72, 6)]
d.line(pts(stream), fill=COFFEE, width=sc(17))
d.line(pts([(x - 5, y) for x, y in stream]), fill=COFFEE_L, width=sc(5))
for ang in range(-70, 75, 24):  # splash crown spikes
    a = math.radians(ang - 90)
    x0, y0 = 706, 912
    x1, y1 = x0 + 40 * math.cos(a), y0 + 40 * math.sin(a)
    d.line(pts([(x0, y0), (x1, y1)]), fill=COFFEE, width=sc(7))
    d.ellipse(box(x1 - 8, y1 - 8, x1 + 8, y1 + 8), fill=COFFEE)
# frozen droplets flying from the impact
for x, y, r in [(640, 742, 11), (884, 724, 12), (946, 800, 9),
                (600, 812, 8), (828, 676, 8)]:
    droplet(d, x, y, r)
# comic motion arcs around the mug
for r in (150, 196):
    d.arc(box(812 - r, 748 - r, 812 + r, 748 + r), start=300, end=28,
          fill=(150, 110, 80, 170), width=sc(7))
# steam curls
for x in (724, 822):
    seq = [(x + 20 * math.sin(t / 26), 742 - t) for t in range(0, 138, 7)]
    d.line(pts(seq), fill=(176, 166, 156, 190), width=sc(8))

# finish: vignette, gentle grade, paper grain
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse(box(-190, -190, 1214, 1214), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
dark = Image.new("RGB", (W, H), (96, 66, 42))
img = Image.composite(img, dark, vig.point(lambda v: 90 + int(v * 0.65)))
img = ImageEnhance.Color(img).enhance(1.07)
img = ImageEnhance.Contrast(img).enhance(1.03)
img = img.resize((1024, 1024), Image.LANCZOS)

out = "/output/entry.png"
os.makedirs("/output", exist_ok=True)
img.save(out, optimize=True)
print(out, img.size, os.path.getsize(out))
