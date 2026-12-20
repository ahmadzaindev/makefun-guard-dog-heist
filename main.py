#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist -- one wordless 1024x1024 PNG.

Stdlib only (the grader has no Pillow): a tiny raster canvas drawn with
ellipse / capsule / polygon primitives, encoded as PNG via zlib+struct.
The gag, readable in three seconds: a beaming guard dog in his cap
proudly stands as a living step-ladder while a raccoon on his back
raids the cookie jar on the kitchen counter, sack already overflowing.
No text anywhere; faces and poses carry it. Fully deterministic.
"""
import math
import os
import struct
import zlib

W = H = 1024

# palette
INK = (43, 32, 28)
WALL = (250, 231, 196)
WALL_D = (243, 214, 164)
FLOOR = (196, 138, 92)
FLOOR_D = (172, 114, 72)
TEAL = (46, 128, 128)
TEAL_D = (34, 102, 104)
WOOD = (146, 92, 52)
WOOD_D = (116, 70, 38)
DOG = (232, 168, 92)
DOG_D = (196, 124, 62)
CREAM = (255, 240, 214)
BROWN = (122, 74, 40)
NAVY = (38, 58, 110)
GOLD = (250, 196, 64)
RED = (208, 64, 64)
PINK = (244, 130, 150)
TONGUE = (240, 110, 130)
GRAY = (150, 152, 160)
GRAY_D = (96, 98, 110)
GLASS = (186, 226, 232)
COOKIE = (206, 150, 84)
CHIP = (92, 54, 30)
WHITE = (255, 252, 246)
CHEESE = (250, 200, 70)
SACK = (168, 128, 84)
SACK_D = (138, 102, 62)

canvas = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i:i + 3] = bytes(color)


def span(y, x0, x1, color):
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0 or not (0 <= y < H):
        return
    i = (y * W + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        span(y, cx - dx, cx + dx, color)


def outlined_ellipse(cx, cy, rx, ry, color, edge=INK, grow=7):
    ellipse(cx, cy, rx + grow, ry + grow, edge)
    ellipse(cx, cy, rx, ry, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def outlined_circle(cx, cy, r, color, edge=INK, grow=6):
    outlined_ellipse(cx, cy, r, r, color, edge, grow)


def rrect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


def outlined_rrect(x0, y0, x1, y1, r, color, edge=INK, grow=7):
    rrect(x0 - grow, y0 - grow, x1 + grow, y1 + grow, r + grow, edge)
    rrect(x0, y0, x1, y1, r, color)


def capsule(x1, y1, x2, y2, width, color):
    r = width / 2
    for y in range(int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 2)):
        for x in range(int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 2)):
            dx, dy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy)
                             / (dx * dx + dy * dy or 1)))
            if math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= r:
                put(x, y, color)


def outlined_capsule(x1, y1, x2, y2, width, color, edge=INK, grow=12):
    capsule(x1, y1, x2, y2, width + grow, edge)
    capsule(x1, y1, x2, y2, width, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(nodes[i]), int(nodes[i + 1]), color)


def outlined_polygon(points, color, edge=INK, width=11):
    polygon(points, color)
    for i in range(len(points)):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % len(points)]
        capsule(x1, y1, x2, y2, width, edge)
    polygon(points, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
               width // 2, color)


def star(cx, cy, r, color):
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((int(cx + rad * math.cos(a)),
                    int(cy + rad * math.sin(a))))
    polygon(pts, color)


def heart(cx, cy, s, color):
    circle(cx - s // 2, cy, s // 2, color)
    circle(cx + s // 2, cy, s // 2, color)
    polygon([(cx - s, cy + s // 4), (cx + s, cy + s // 4),
             (cx, cy + s + s // 3)], color)


def cookie(cx, cy, r):
    outlined_circle(cx, cy, r, COOKIE, BROWN, 4)
    for dx, dy in ((-0.4, -0.3), (0.25, -0.45), (0.45, 0.25),
                   (-0.2, 0.4), (0.05, 0.05)):
        circle(cx + int(dx * r), cy + int(dy * r), max(4, r // 6), CHIP)


def donut(cx, cy, r, icing):
    outlined_circle(cx, cy, r, COOKIE, BROWN, 4)
    circle(cx, cy - r // 8, int(r * 0.82), icing)
    outlined_circle(cx, cy, r // 3, WALL, BROWN, 3)
    for dx, dy, c in ((-0.5, -0.4, WHITE), (0.4, -0.55, GOLD),
                      (0.55, 0.3, TEAL), (-0.45, 0.45, RED)):
        capsule(cx + int(dx * r) - 6, cy + int(dy * r),
                cx + int(dx * r) + 6, cy + int(dy * r) + 4, 5, c)


def cupcake(cx, cy, s, icing):
    outlined_polygon([(cx - s, cy), (cx + s, cy),
                      (cx + s * 2 // 3, cy + s + s // 2),
                      (cx - s * 2 // 3, cy + s + s // 2)], RED)
    for dx in (-s // 2, 0, s // 2):
        capsule(cx + dx, cy + 8, cx + dx * 2 // 3, cy + s + s // 2 - 8,
                6, WHITE)
    outlined_ellipse(cx, cy - s // 3, s, s * 2 // 3, icing)
    outlined_circle(cx, cy - s - s // 4, s // 3, RED)


def draw():
    # ---- kitchen: wall, floor, one lamp, nothing fussy ----
    rect(0, 0, W - 1, 824, WALL)
    rect(0, 825, W - 1, H - 1, FLOOR)
    for x in range(0, W, 170):
        capsule(x, 825, x - 90, H, 6, FLOOR_D)
    capsule(0, 825, W, 825, 8, FLOOR_D)
    capsule(150, 0, 150, 92, 8, INK)
    outlined_polygon([(92, 150), (208, 150), (176, 88), (124, 88)], GOLD)
    circle(150, 168, 17, (255, 240, 170))
    # soft shadows
    ellipse(400, 958, 340, 42, FLOOR_D)
    ellipse(800, 958, 230, 36, FLOOR_D)

    # ---- counter with cabinets (right) ----
    outlined_rrect(588, 452, 1006, 946, 18, TEAL)
    for x0 in (618, 768):
        outlined_rrect(x0, 500, x0 + 128, 700, 12, TEAL_D, INK, 5)
        outlined_rrect(x0, 730, x0 + 128, 900, 12, TEAL_D, INK, 5)
        capsule(x0 + 98, 596, x0 + 98, 640, 12, GOLD)
        capsule(x0 + 98, 806, x0 + 98, 850, 12, GOLD)
    outlined_rrect(556, 402, 1023, 456, 14, WOOD)
    capsule(576, 430, 1006, 430, 7, WOOD_D)

    # ---- snacks on the counter: the prize ----
    # open cookie jar, lid off beside it
    outlined_rrect(692, 262, 838, 404, 26, GLASS)
    for cx, cy, r in ((735, 362, 34), (792, 372, 30), (762, 322, 32),
                      (724, 300, 26), (800, 308, 24)):
        cookie(cx, cy, r)
    outlined_rrect(682, 240, 848, 272, 14, RED)          # jar rim
    cupcake(958, 318, 36, PINK)
    donut(632, 388, 32, (140, 90, 60))
    # cheese wedge
    outlined_polygon([(838, 402), (918, 402), (918, 348)], CHEESE)
    for cx, cy, r in ((892, 386, 12), (862, 394, 8), (902, 366, 7)):
        outlined_circle(cx, cy, r, (232, 168, 50), (196, 140, 34), 3)
    cookie(612, 414, 24)
    cookie(968, 418, 22)

    # ---- the guard dog: a proud living step-ladder ----
    # wagging tail + motion arcs (behind body, right)
    outlined_capsule(606, 628, 692, 502, 44, DOG)
    outlined_circle(696, 496, 27, CREAM)
    for r in (48, 80):
        arc(696, 496, r, math.pi * 1.12, math.pi * 1.52, 13, WOOD_D)
    # legs and big paws
    for x in (238, 520):
        outlined_capsule(x, 742, x, 912, 74, DOG)
        outlined_ellipse(x + 14, 930, 62, 30, CREAM)
        for dx in (-26, 2, 30):
            capsule(x + 14 + dx, 912, x + 14 + dx, 938, 6, DOG_D)
    # body and belly
    outlined_ellipse(392, 648, 272, 152, DOG)
    ellipse(400, 696, 196, 96, CREAM)
    circle(560, 580, 44, DOG_D)                          # spot
    # head, clear of the sack so the dopey grin carries the joke
    outlined_ellipse(82, 430, 50, 116, BROWN)            # floppy ears
    outlined_ellipse(338, 430, 50, 116, BROWN)
    outlined_ellipse(210, 448, 148, 138, DOG)
    # guard cap with gold badge, sitting high so the eyes show
    outlined_polygon([(102, 348), (318, 348), (284, 248), (136, 248)],
                     NAVY)
    outlined_ellipse(210, 354, 126, 24, NAVY)
    star(210, 298, 29, GOLD)
    # dopey, delighted face: raised brows, happy eyes, huge grin, tongue
    arc(152, 400, 32, math.pi * 1.15, math.pi * 1.85, 11, INK)
    arc(270, 400, 32, math.pi * 1.15, math.pi * 1.85, 11, INK)
    outlined_circle(154, 434, 17, INK, INK, 2)
    outlined_circle(268, 434, 17, INK, INK, 2)
    circle(160, 428, 6, WHITE)
    circle(274, 428, 6, WHITE)
    outlined_ellipse(211, 516, 84, 56, CREAM)            # muzzle
    outlined_ellipse(211, 486, 34, 24, INK)              # nose
    ellipse(199, 478, 11, 7, (110, 96, 92))
    arc(211, 502, 60, math.pi * 0.12, math.pi * 0.88, 13, INK)
    outlined_ellipse(244, 564, 29, 44, TONGUE)           # lolling tongue
    capsule(244, 532, 244, 592, 6, (206, 80, 102))
    circle(122, 508, 23, PINK)                           # blush
    circle(302, 508, 23, PINK)
    # collar + tag
    arc(210, 528, 118, math.pi * 0.16, math.pi * 0.84, 28, RED)
    outlined_circle(210, 656, 23, GOLD)

    # ---- the raccoon thief, standing on the dog's back ----
    # striped tail curling behind
    tail = [(478, 520), (418, 502), (376, 450), (384, 394), (430, 364)]
    band = 0
    for i in range(len(tail) - 1):
        x1, y1 = tail[i]
        x2, y2 = tail[i + 1]
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) // 26))
        for s in range(steps):
            ax = x1 + (x2 - x1) * s / steps
            ay = y1 + (y2 - y1) * s / steps
            bx = x1 + (x2 - x1) * (s + 1) / steps
            by = y1 + (y2 - y1) * (s + 1) / steps
            outlined_capsule(int(ax), int(ay), int(bx), int(by), 48,
                             GRAY if band % 2 == 0 else GRAY_D)
            band += 1
    # sack of loot in the far paw, already overflowing, low over the
    # dog's belly so it never covers his face
    outlined_ellipse(372, 656, 82, 98, SACK)
    outlined_polygon([(326, 584), (418, 584), (394, 534), (350, 534)],
                     SACK_D)
    cookie(348, 542, 26)
    donut(402, 536, 25, PINK)
    capsule(336, 676, 408, 676, 8, SACK_D)
    outlined_rrect(344, 692, 400, 738, 10, (188, 150, 102), SACK_D, 4)
    # body, belly, feet planted on the dog
    outlined_ellipse(556, 446, 92, 116, GRAY)
    ellipse(562, 478, 58, 78, CREAM)
    outlined_ellipse(506, 562, 44, 20, GRAY_D)
    outlined_ellipse(612, 562, 44, 20, GRAY_D)
    # arm stretched deep into the cookie jar
    outlined_capsule(614, 412, 742, 300, 44, GRAY)
    outlined_circle(748, 296, 27, GRAY_D)
    cookie(770, 262, 30)                                 # the grab
    # other arm clutching the sack
    outlined_capsule(496, 432, 410, 566, 44, GRAY)
    outlined_circle(406, 574, 26, GRAY_D)
    # head: ears, mask, stuffed cheeks, smug grin
    outlined_polygon([(494, 300), (506, 224), (556, 272)], GRAY)
    outlined_polygon([(624, 300), (612, 224), (562, 272)], GRAY)
    polygon([(512, 282), (518, 244), (544, 272)], PINK)
    polygon([(606, 282), (600, 244), (574, 272)], PINK)
    outlined_circle(559, 322, 84, GRAY)
    circle(494, 372, 34, GRAY)                           # bulging cheeks
    circle(624, 372, 34, GRAY)
    outlined_ellipse(559, 322, 84, 40, GRAY_D, GRAY_D, 2)  # mask band
    outlined_circle(524, 318, 15, WHITE, INK, 3)
    outlined_circle(594, 318, 15, WHITE, INK, 3)
    circle(530, 320, 8, INK)                             # eyes on the jar
    circle(600, 320, 8, INK)
    arc(524, 292, 24, math.pi * 1.1, math.pi * 1.8, 9, INK)
    arc(594, 292, 24, math.pi * 1.2, math.pi * 1.9, 9, INK)
    outlined_ellipse(559, 378, 46, 34, CREAM)            # snout
    outlined_ellipse(559, 362, 17, 12, INK)              # nose
    arc(559, 368, 34, math.pi * 0.15, math.pi * 0.85, 10, INK)
    cookie(616, 398, 24)                                 # cookie in cheek

    # crumbs raining from jar to sack + friendly hearts over the dog
    for cx, cy, r in ((660, 340, 8), (616, 398, 7), (560, 300, 7),
                      (420, 452, 8), (388, 540, 7), (700, 430, 7)):
        circle(cx, cy, r, COOKIE)
    heart(96, 252, 26, PINK)
    heart(428, 222, 20, PINK)
    heart(150, 150, 17, (244, 160, 175))


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += canvas[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    with open(out, "wb") as f:
        f.write(data)
    print(out, len(data), "bytes, 1024x1024")


if __name__ == "__main__":
    main()
