#!/usr/bin/env python3
"""The Frosting Verdict: a tiny flour-dusted kitchen robot proudly holds
a hilariously lopsided sourdough loaf on a tray while piping a pink
frosting swirl onto it, as a wide-eyed orange cat judges the result.
Procedural 1024x1024 PNG, Python standard library only, deterministic.
Writes /output/entry.png (falls back to ./entry.png). No text in image.
"""
import math
import os
import random
import struct
import zlib

SS = 2
OUT = 1024
W = H = OUT * SS
px = bytearray(W * H * 3)


def span(y, x0, x1, col, a=1.0):
    if y < 0 or y >= H or a <= 0:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    if a >= 1.0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)
    else:
        r, g, b = col; ia = 1.0 - a
        base = (y * W + x0) * 3
        for k in range(x1 - x0 + 1):
            i = base + k * 3
            px[i] = int(r * a + px[i] * ia)
            px[i + 1] = int(g * a + px[i + 1] * ia)
            px[i + 2] = int(b * a + px[i + 2] * ia)


def S(v):
    return v * SS


def ellipse(cx, cy, rx, ry, col, a=1.0):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, col, a)


def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)


def rrect(x0, y0, x1, y1, rad, col, a=1.0):
    x0, y0, x1, y1, rad = S(x0), S(y0), S(x1), S(y1), S(rad)
    for y in range(int(y0), int(y1) + 1):
        if y < y0 + rad:
            t = (y - (y0 + rad)) / rad
            inset = rad - rad * math.sqrt(max(0.0, 1 - t * t))
        elif y > y1 - rad:
            t = (y - (y1 - rad)) / rad
            inset = rad - rad * math.sqrt(max(0.0, 1 - t * t))
        else:
            inset = 0
        span(y, x0 + inset, x1 - inset, col, a)


def poly(points, col, a=1.0):
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col, a)


def line(x1, y1, x2, y2, width, col, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, col, a)


def path(points, width, col, a=1.0):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0],
             points[i + 1][1], width, col, a)


def arc(cx, cy, rx, ry, a0, a1, width, col, alpha=1.0):
    steps = 60
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
           for i in range(steps + 1)]
    path(pts, width, col, alpha)


def sparkle(cx, cy, r, col):
    poly([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy),
          (cx + r * .22, cy + r * .22), (cx, cy + r),
          (cx - r * .22, cy + r * .22), (cx - r, cy),
          (cx - r * .22, cy - r * .22)], col)


# palette
INK = (38, 30, 46)
CREAM = (255, 243, 219)
FLOUR = (255, 252, 244)
CORAL = (244, 105, 84)
PINK = (248, 140, 178)
TEAL = (46, 160, 158)
DTEAL = (24, 96, 102)
AMBER = (255, 190, 74)
CRUST = (196, 116, 44)
DCRUST = (138, 72, 28)
GOLD = (232, 164, 76)
CAT = (240, 140, 60)
DCAT = (196, 96, 36)


def background():
    for y in range(OUT):
        t = y / OUT
        col = (int(24 + 46 * t), int(62 + 30 * t), int(78 - 8 * t))
        span(S(y), 0, W - 1, col)
        span(S(y) + 1, 0, W - 1, col)
    # warm spotlight behind the heroes
    ellipse(512, 470, 470, 430, (255, 214, 150), 0.30)
    ellipse(512, 470, 360, 340, (255, 226, 170), 0.28)
    # hanging lamp glow dots, bunting-free and simple
    for x in (120, 300, 724, 904):
        line(x, 0, x, 58, 5, INK, 0.55)
        circle(x, 76, 20, AMBER, 0.9)
        circle(x, 76, 34, AMBER, 0.22)
    # counter
    rrect(-20, 798, 1044, 1044, 10, (122, 74, 44))
    rrect(-20, 798, 1044, 846, 10, (166, 106, 60))
    for x in range(60, 1024, 150):
        line(x, 880, x + 90, 880, 5, (96, 56, 34), 0.5)
        line(x + 40, 950, x + 130, 950, 5, (96, 56, 34), 0.4)
    ellipse(400, 820, 230, 26, (60, 34, 24), 0.35)
    ellipse(720, 828, 250, 24, (60, 34, 24), 0.35)


def flour_cloud():
    for cx, cy, rx, ry, a in ((300, 128, 120, 52, .55), (408, 102, 96, 46, .5),
                               (196, 168, 84, 40, .45), (500, 150, 70, 34, .4),
                               (352, 170, 130, 44, .45)):
        ellipse(cx, cy, rx, ry, FLOUR, a)
    rng = random.Random(7)
    for _ in range(90):
        x = rng.uniform(90, 620); y = rng.uniform(50, 300)
        circle(x, y, rng.uniform(2, 6), FLOUR, rng.uniform(.35, .85))


def robot():
    # feet and legs on the counter
    rrect(318, 742, 392, 812, 24, DTEAL)
    rrect(428, 742, 502, 812, 24, DTEAL)
    ellipse(352, 812, 62, 20, INK)
    ellipse(468, 812, 62, 20, INK)
    # raised far arm (behind head) reaching over toward the loaf
    path([(330, 520), (300, 390), (392, 272), (540, 214)], 46, TEAL)
    path([(330, 520), (300, 390), (392, 272), (540, 214)], 46, INK, 0.0)
    # body
    rrect(292, 452, 528, 762, 74, TEAL)
    rrect(292, 452, 528, 762, 74, TEAL)
    ellipse(410, 620, 104, 128, CREAM)          # apron belly
    rrect(330, 486, 490, 540, 24, CORAL)        # apron bib strap band
    circle(410, 612, 34, (255, 255, 255))
    circle(410, 612, 26, CORAL)
    sparkle(410, 612, 15, CREAM)
    for x in (352, 410, 468):
        circle(x, 712, 9, DTEAL)
    # head
    rrect(252, 218, 568, 472, 92, CREAM)
    rrect(252, 218, 568, 472, 92, CREAM)
    ellipse(410, 250, 150, 34, (255, 255, 255), 0.65)
    # ear knobs
    circle(248, 352, 34, CORAL); circle(572, 352, 34, CORAL)
    circle(248, 352, 16, AMBER); circle(572, 352, 16, AMBER)
    # face screen
    rrect(292, 262, 528, 436, 70, (30, 38, 58))
    ellipse(356, 300, 62, 24, (255, 255, 255), 0.16)
    # big earnest eyes looking right at the loaf
    for cx in (366, 462):
        ellipse(cx, 340, 30, 40, (140, 240, 235))
        ellipse(cx + 13, 340, 15, 24, INK)
        circle(cx + 17, 328, 7, (255, 255, 255))
    arc(414, 372, 44, 34, 0.25, math.pi - 0.25, 11, (140, 240, 235))
    ellipse(322, 398, 26, 14, PINK, 0.75)
    ellipse(506, 398, 26, 14, PINK, 0.75)
    # chef hat, tilted, dusted in flour
    ellipse(410, 206, 150, 46, FLOUR)
    circle(322, 168, 66, FLOUR); circle(420, 138, 80, FLOUR)
    circle(512, 172, 60, FLOUR)
    rrect(288, 188, 532, 240, 22, (240, 232, 214))
    arc(360, 168, 44, 34, math.pi * .9, math.pi * 1.7, 7, (214, 202, 180))
    arc(470, 150, 40, 32, math.pi * 1.1, math.pi * 1.9, 7, (214, 202, 180))
    # flour dust on head and body
    rng = random.Random(11)
    for _ in range(46):
        x = rng.uniform(280, 545); y = rng.uniform(230, 740)
        circle(x, y, rng.uniform(2.5, 7), FLOUR, rng.uniform(.3, .7))


def loaf_and_tray():
    # tray held out to the right
    ellipse(728, 652, 238, 40, (70, 78, 96))
    ellipse(728, 640, 238, 40, (150, 164, 188))
    ellipse(728, 636, 206, 30, (196, 208, 226))
    # lopsided loaf: small base, huge bulge leaning right and up
    blobs = [(700, 540, 205, 118), (790, 452, 150, 138), (852, 382, 96, 104),
             (612, 500, 118, 96), (742, 402, 132, 104)]
    for cx, cy, rx, ry in blobs:      # dark crust rim
        ellipse(cx, cy + 10, rx + 9, ry + 9, DCRUST)
    for cx, cy, rx, ry in blobs:
        ellipse(cx, cy, rx, ry, GOLD)
    ellipse(716, 486, 168, 92, CRUST, 0.55)
    ellipse(820, 386, 74, 72, (248, 196, 112), 0.8)
    # score slashes
    for cx, cy, ln in ((646, 500, 86), (742, 452, 96), (832, 392, 74)):
        arc(cx, cy, ln, 30, math.pi * 1.08, math.pi * 1.82, 15, CREAM)
        arc(cx, cy + 8, ln, 30, math.pi * 1.08, math.pi * 1.82, 6, DCRUST, .6)
    # pink frosting swirl piped on the highest bulge
    for cx, cy, rx, ry in ((858, 292, 62, 30), (858, 264, 46, 26),
                           (858, 240, 30, 20)):
        ellipse(cx, cy, rx, ry, PINK)
    # flour dusting baked onto the crust, as sourdough wears it
    for cx, cy, rx, ry in ((620, 452, 62, 24), (768, 560, 84, 26),
                           (884, 470, 40, 20), (700, 382, 52, 20)):
        ellipse(cx, cy, rx, ry, FLOUR, 0.22)
    ellipse(728, 612, 190, 34, DCRUST, 0.45)     # baked underside shade
    # frosting drips
    for x, y, r in ((806, 322, 13), (902, 318, 11), (858, 330, 12)):
        ellipse(x, y, r, r + 12, PINK)


def piping_and_arm():
    # near arm under the tray
    path([(500, 590), (592, 648), (668, 676)], 48, TEAL)
    circle(682, 678, 34, CREAM)                  # hand under tray
    # raised arm sweeping over the chef hat, drawn in front so it reads
    path([(322, 540), (272, 452), (262, 360), (306, 272), (398, 214),
          (492, 202), (536, 206)], 42, TEAL)
    # piping bag: fat twisted cone tapering to a metal tip over the swirl
    poly([(516, 146), (612, 158), (856, 212), (856, 240), (606, 238),
          (512, 220)], (255, 250, 238))
    poly([(612, 158), (856, 212), (856, 240), (606, 238)], PINK, 0.45)
    ellipse(524, 184, 30, 40, (255, 250, 238))   # rounded fat end
    for t in (0.25, 0.5, 0.75):                  # squeeze bands
        x = 612 + (856 - 612) * t
        y0 = 158 + (212 - 158) * t; y1 = 238 + (240 - 238) * t
        line(x, y0 + 4, x - 14, y1 - 4, 7, (226, 120, 158), 0.7)
    poly([(512, 146), (472, 118), (500, 196), (462, 224), (514, 222)],
         (240, 232, 214))                        # twisted tail of the bag
    poly([(852, 208), (898, 222), (852, 244)], (120, 130, 150))  # nozzle
    circle(540, 212, 37, CREAM)                  # gripping hand
    for dx in (-20, 0, 20):
        circle(540 + dx, 184, 14, CREAM)
    line(884, 226, 864, 240, 10, PINK)           # frosting strand
    circle(810, 254, 18, (214, 40, 70))          # cherry in front of swirl
    arc(810, 236, 18, 20, math.pi * 1.1, math.pi * 1.95, 6, (70, 120, 60))
    circle(803, 247, 5, (255, 255, 255), 0.9)


def cat():
    # tail curling up behind, slim and striped so it never reads as an arm
    tail = [(930, 812), (972, 762), (980, 700), (962, 646), (928, 618)]
    path(tail, 25, CAT)
    for x, y in ((976, 726), (968, 672)):
        line(x - 12, y + 8, x + 12, y - 8, 8, DCAT)
    circle(928, 618, 15, CREAM)
    # sitting body
    ellipse(856, 782, 92, 76, CAT)
    ellipse(856, 800, 54, 52, CREAM)
    ellipse(798, 848, 44, 18, CAT)
    ellipse(916, 848, 44, 18, CAT)
    # head with ears, tilted up at the loaf
    poly([(790, 700), (782, 622), (842, 668)], CAT)
    poly([(922, 700), (930, 622), (870, 668)], CAT)
    poly([(798, 688), (794, 642), (828, 668)], PINK)
    poly([(914, 688), (918, 642), (884, 668)], PINK)
    circle(856, 716, 82, CAT)
    for x in (824, 856, 888):                    # forehead stripes
        line(x, 646, x, 676, 9, DCAT)
    ellipse(856, 748, 44, 32, CREAM)             # muzzle
    # huge surprised eyes looking up-left
    for cx in (822, 890):
        ellipse(cx, 706, 24, 30, (255, 255, 255))
        ellipse(cx - 7, 696, 11, 17, INK)
        circle(cx - 10, 688, 4, (255, 255, 255))
    poly([(846, 736), (866, 736), (856, 748)], (214, 90, 110))  # nose
    ellipse(856, 768, 13, 16, INK)               # little O mouth
    ellipse(856, 772, 8, 9, (214, 90, 110))
    for dy in (-8, 4):                           # whiskers
        line(806, 742 + dy, 744, 732 + dy * 2, 4, CREAM, .85)
        line(906, 742 + dy, 968, 732 + dy * 2, 4, CREAM, .85)
    # one paw raised in judgement, dusted white
    path([(800, 790), (748, 736)], 30, CAT)
    circle(742, 730, 24, FLOUR)
    for dx, dy in ((-16, -14), (0, -20), (16, -14)):
        circle(742 + dx, 730 + dy, 9, FLOUR)


def props():
    # flour sack, lower left: slumped sides, folded cuff, flour heaped up
    poly([(84, 852), (104, 724), (132, 700), (206, 700), (234, 728),
          (252, 852)], (232, 214, 182))
    poly([(104, 724), (132, 700), (206, 700), (234, 728), (228, 756),
          (112, 756)], (214, 192, 156))
    ellipse(169, 702, 52, 24, FLOUR)
    ellipse(169, 694, 34, 16, (255, 255, 255))
    line(112, 756, 228, 756, 6, (188, 162, 122))
    sparkle(169, 800, 26, CORAL)
    ellipse(169, 856, 92, 14, (60, 34, 24), 0.3)
    # rolling pin on the counter
    line(268, 866, 448, 842, 34, (214, 164, 104))
    line(238, 870, 282, 864, 16, CORAL)
    line(434, 844, 478, 838, 16, CORAL)
    # scattered flour and sparkles
    rng = random.Random(23)
    for _ in range(40):
        circle(rng.uniform(60, 970), rng.uniform(812, 900),
               rng.uniform(2, 6), FLOUR, rng.uniform(.3, .7))
    for x, y, r in ((150, 420, 24), (946, 300, 22), (620, 120, 20),
                    (96, 600, 18), (968, 520, 18)):
        sparkle(x, y, r, AMBER)


def draw_scene():
    background()
    flour_cloud()
    robot()
    loaf_and_tray()
    piping_and_arm()
    cat()
    props()


def write_png(path, rgb):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        for x in range(OUT):
            o = (y * OUT + x) * 3
            for ch in range(3):
                s = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * W + x * SS) * 3 + ch
                    for dx in range(SS):
                        s += px[base + dx * 3]
                out[o + ch] = s // (SS * SS)
    return bytes(out)


def main():
    draw_scene()
    rgb = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        size = write_png(path, rgb)
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        size = write_png(path, rgb)
    print(f"wrote {path} ({size} bytes, {OUT}x{OUT})")


if __name__ == "__main__":
    main()
