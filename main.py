#!/usr/bin/env python3
"""The Cat Is Innocent.

Pure-stdlib raster drawing: a prim orange cat with a halo, sitting beside a
tipped-over empty goldfish bowl. Wet pawprints lead from the bowl to the
cat, and a tiny fish tail sticks out of the corner of its mouth.

Writes one PNG to $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png.
"""

import math
import os
import struct
import zlib

W = H = 1024

# Palette: dark teal wall and a cream spotlight arch make the orange cat
# (and the gold halo) pop even at thumbnail size.
WALL = (31, 72, 88)
WALL_DARK = (24, 56, 69)
FLOOR = (234, 217, 174)
ARCH = (250, 238, 205)
RUG = (217, 108, 74)
RUG_IN = (232, 139, 98)
INK = (54, 32, 20)          # warm near-black for outlines
CAT = (245, 154, 60)        # orange
CAT_DARK = (217, 111, 30)   # stripes
CREAM = (255, 240, 208)
PINK = (244, 143, 160)
GOLD = (255, 205, 55)
GOLD_DARK = (214, 154, 20)
GLASS = (168, 220, 235)
GLASS_IN = (110, 190, 215)
WATER = (120, 205, 230)
WET = (22, 88, 110)         # wet pawprints: dark enough to read on the rug
FISH = (255, 84, 55)        # coral-red fish tail: contrasts with the cat
WHITE = (255, 255, 255)


class Canvas:
    """Tiny RGB raster canvas backed by a bytearray."""

    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.px = bytearray(background * (width * height))

    def blend(self, x, y, color, alpha=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 255:
                self.px[i:i + 3] = bytes(color)
            elif alpha > 0:
                inv = 255 - alpha
                self.px[i] = (color[0] * alpha + self.px[i] * inv) // 255
                self.px[i + 1] = (color[1] * alpha + self.px[i + 1] * inv) // 255
                self.px[i + 2] = (color[2] * alpha + self.px[i + 2] * inv) // 255

    def rect(self, x0, y0, x1, y1, color, alpha=255):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.blend(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            span = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
            for x in range(max(0, cx - span), min(self.w, cx + span + 1)):
                self.blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def outlined_ellipse(self, cx, cy, rx, ry, color, outline=INK, width=11,
                         alpha=255):
        self.ellipse(cx, cy, rx + width, ry + width, outline)
        self.ellipse(cx, cy, rx, ry, color, alpha)

    def polygon(self, points, color, alpha=255):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        n = len(points)
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            for x in range(max(0, min(xs)), min(self.w, max(xs) + 1)):
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = points[i]
                    xj, yj = points[j]
                    if (yi > y) != (yj > y):
                        x_cross = xi + (y - yi) * (xj - xi) / (yj - yi)
                        if x < x_cross:
                            inside = not inside
                    j = i
                if inside:
                    self.blend(x, y, color, alpha)

    def outlined_polygon(self, points, color, outline=INK, width=9, alpha=255):
        self.polygon(points, color, alpha)
        for i in range(len(points)):
            self.thick_line(points[i], points[(i + 1) % len(points)],
                            width, outline)

    def thick_line(self, p0, p1, width, color, alpha=255):
        dist = max(1, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1])))
        r = max(1, width // 2)
        for step in range(dist + 1):
            t = step / dist
            x = round(p0[0] + (p1[0] - p0[0]) * t)
            y = round(p0[1] + (p1[1] - p0[1]) * t)
            self.circle(x, y, r, color, alpha)

    def polyline(self, points, width, color, alpha=255):
        for i in range(len(points) - 1):
            self.thick_line(points[i], points[i + 1], width, color, alpha)

    def ellipse_ring(self, cx, cy, rx, ry, width, color):
        steps = 220
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            self.circle(round(cx + rx * math.cos(a)),
                        round(cy + ry * math.sin(a)), width // 2, color)

    def to_png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)  # filter type: none
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


def pawprint(c, cx, cy, scale=1.0):
    """One wet pawprint: a main pad plus three toes."""
    c.ellipse(cx, cy, int(26 * scale), int(20 * scale), WET, alpha=215)
    for dx, dy in ((-30, -22), (0, -32), (30, -22)):
        c.ellipse(cx + int(dx * scale), cy + int(dy * scale),
                  int(11 * scale), int(14 * scale), WET, alpha=215)


def draw():
    c = Canvas(W, H, WALL)

    # Room: floor band, cream spotlight arch behind the cat, rug.
    c.rect(0, 724, W, H, FLOOR)
    c.rect(0, 712, W, 726, WALL_DARK)
    c.circle(592, 468, 372, ARCH)
    c.rect(220, 468, 964, 726, ARCH)  # square off the arch sides
    c.outlined_ellipse(560, 902, 448, 104, RUG, width=10)
    c.ellipse(560, 902, 372, 76, RUG_IN)

    # --- Tipped-over empty goldfish bowl (left foreground) ---
    # Spilled water puddle reaching toward the cat.
    c.ellipse(268, 908, 238, 54, WATER, alpha=190)
    c.ellipse(268, 908, 238, 54, WATER, alpha=70)
    c.polygon([(300, 852), (470, 896), (486, 926), (320, 934)],
              WATER, alpha=170)
    # Glass body lying on its side, opening facing the cat. Kept translucent
    # so the bowl reads as visibly EMPTY.
    c.outlined_ellipse(196, 772, 128, 128, GLASS, outline=(28, 84, 102),
                       width=12, alpha=165)
    c.ellipse(196, 772, 104, 104, GLASS_IN, alpha=70)
    # Flat base of the bowl, now facing left; a little water still inside.
    c.outlined_ellipse(88, 772, 17, 64, GLASS_IN, outline=(28, 84, 102),
                       width=8, alpha=160)
    c.ellipse(214, 864, 82, 26, WATER, alpha=170)
    # Glass highlight arc.
    hl = []
    for i in range(17):
        a = math.radians(150 + 95 * i / 16)
        hl.append((round(196 + 92 * math.cos(a)),
                   round(772 + 92 * math.sin(a))))
    c.polyline(hl, 13, WHITE, alpha=190)
    # The open mouth of the bowl, tipped toward the puddle.
    c.outlined_ellipse(306, 806, 44, 96, (205, 240, 250),
                       outline=(28, 84, 102), width=11)
    c.ellipse(306, 806, 27, 76, (74, 150, 180))
    # Spilled pebbles and droplets around the bowl.
    for px, py, pr, col in ((140, 934, 14, (150, 140, 130)),
                            (198, 956, 11, (110, 165, 160)),
                            (368, 900, 11, (190, 170, 150))):
        c.outlined_ellipse(px, py, pr, int(pr * 0.72), col, width=5)
    for dx, dy, dr in ((372, 866, 9), (424, 878, 8), (120, 892, 8)):
        c.circle(dx, dy, dr, WATER, alpha=220)

    # --- The cat: big, prim, front and centre-right ---
    cat_x = 592
    # Tail curled smoothly around the right side, tip resting in front.
    tail = [(748, 738), (798, 778), (836, 826), (854, 878), (842, 926),
            (798, 958), (748, 972), (716, 970)]
    c.polyline(tail, 74, INK)
    c.polyline(tail, 54, CAT)
    c.thick_line((828, 842), (862, 872), 15, CAT_DARK)   # tail stripes
    c.thick_line((820, 918), (852, 894), 15, CAT_DARK)
    c.circle(716, 970, 27, CREAM)  # pale tail tip, beside the right paw

    # Body and belly.
    c.outlined_ellipse(cat_x, 742, 228, 252, CAT, width=12)
    c.ellipse(cat_x, 784, 126, 168, CREAM)

    # Front legs together, paws side by side: maximum primness.
    for leg_x in (cat_x - 62, cat_x + 62):
        c.outlined_ellipse(leg_x, 852, 50, 128, CAT, width=10)
        c.outlined_ellipse(leg_x, 966, 64, 36, CREAM, width=9)

    # Ears (behind the head circle).
    c.outlined_polygon([(cat_x - 196, 360), (cat_x - 168, 168),
                        (cat_x - 28, 282)], CAT, width=11)
    c.outlined_polygon([(cat_x + 196, 360), (cat_x + 168, 168),
                        (cat_x + 28, 282)], CAT, width=11)
    c.polygon([(cat_x - 168, 322), (cat_x - 154, 216), (cat_x - 74, 282)],
              PINK)
    c.polygon([(cat_x + 168, 322), (cat_x + 154, 216), (cat_x + 74, 282)],
              PINK)

    # Head.
    c.outlined_ellipse(cat_x, 438, 208, 196, CAT, width=12)
    # Forehead stripes.
    for dx in (-72, 0, 72):
        c.thick_line((cat_x + dx, 268), (cat_x + dx, 326), 20, CAT_DARK)
    # Cheek stripes.
    c.thick_line((cat_x - 196, 470), (cat_x - 138, 486), 17, CAT_DARK)
    c.thick_line((cat_x + 196, 470), (cat_x + 138, 486), 17, CAT_DARK)

    # Cream muzzle, blush.
    c.ellipse(cat_x, 522, 122, 78, CREAM)
    c.ellipse(cat_x - 148, 516, 38, 24, PINK, alpha=150)
    c.ellipse(cat_x + 148, 516, 38, 24, PINK, alpha=150)

    # Smugly closed eyes: serene downward arcs.
    for eye_x in (cat_x - 92, cat_x + 92):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((round(eye_x - 52 + 104 * t),
                        round(424 + 30 * math.sin(math.pi * t))))
        c.polyline(pts, 15, INK)

    # Nose and tiny composed mouth.
    c.outlined_polygon([(cat_x - 24, 492), (cat_x + 24, 492),
                        (cat_x, 518)], PINK, width=7)
    c.polyline([(cat_x, 518), (cat_x, 534)], 8, INK)
    mouth = []
    for i in range(17):
        t = i / 16
        mouth.append((round(cat_x - 34 + 68 * t),
                      round(534 + 16 * math.sin(math.pi * t))))
    c.polyline(mouth, 9, INK)

    # Whiskers and paw toe lines.
    for p0, p1 in (((cat_x - 104, 502), (cat_x - 218, 480)),
                   ((cat_x - 108, 526), (cat_x - 212, 534)),
                   ((cat_x + 100, 478), (cat_x + 205, 438))):
        c.thick_line(p0, p1, 7, INK, alpha=175)
    for paw_x in (cat_x - 62, cat_x + 62):
        c.thick_line((paw_x - 20, 944), (paw_x - 20, 972), 7, INK, alpha=160)
        c.thick_line((paw_x + 20, 944), (paw_x + 20, 972), 7, INK, alpha=160)

    # THE PUNCHLINE: a tiny fish tail sticking out of the mouth's corner.
    # Deep fork notch and radiating fin stripes so it reads as a tail,
    # not a triangle, even at thumbnail size.
    tx, ty = cat_x + 30, 550
    # Wide vertical base at the cheek, two filled fan lobes and a fork
    # notch between them. (A point base collapses each lobe to a sliver:
    # the lobe triangles need the long base edge to have any area.)
    tail_fin = [(tx, ty), (tx + 32, ty - 34), (tx + 112, ty - 86),
                (tx + 66, ty), (tx + 116, ty + 88), (tx + 32, ty + 34)]
    c.outlined_polygon(tail_fin, FISH, width=10)
    c.thick_line((tx + 30, ty - 8), (tx + 88, ty - 58), 9, GOLD)
    c.thick_line((tx + 30, ty + 8), (tx + 92, ty + 60), 9, GOLD)
    c.thick_line((tx + 28, ty), (tx + 56, ty), 9, GOLD)

    # Wet pawprints in the FOREGROUND: bowl -> straight to the cat's feet.
    # Drawn after the cat so the evidence trail is never covered up.
    pawprint(c, 262, 940, 1.0)
    pawprint(c, 352, 974, 1.1)
    pawprint(c, 442, 952, 1.05)

    # Halo, floating serenely above the ears, with small sparkles.
    for sx, sy, sr in ((372, 92, 26), (816, 76, 30), (852, 188, 20)):
        c.polygon([(sx, sy - sr), (sx + sr // 3, sy - sr // 3),
                   (sx + sr, sy), (sx + sr // 3, sy + sr // 3),
                   (sx, sy + sr), (sx - sr // 3, sy + sr // 3),
                   (sx - sr, sy), (sx - sr // 3, sy - sr // 3)], GOLD)
    c.ellipse_ring(cat_x, 118, 148, 40, 34, INK)
    c.ellipse_ring(cat_x, 118, 148, 40, 22, GOLD)
    c.ellipse_ring(cat_x, 112, 148, 40, 8, (255, 232, 140))

    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(draw().to_png_bytes())
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
