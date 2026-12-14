#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Pure-stdlib 1024x1024 PNG. No PIL / third-party dependency: shapes are
rasterised into an RGB buffer and encoded with zlib + struct.
Writes /output/entry.png, falling back to ./output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024

# palette
CREAM = (255, 227, 179)
WALL = (250, 205, 150)
TILE = (238, 183, 124)
WOOD = (146, 90, 52)
WOOD_D = (110, 63, 36)
TEAL = (43, 156, 158)
TEAL_D = (27, 105, 112)
STEEL = (196, 222, 222)
DARK = (38, 42, 52)
WHITE = (255, 252, 245)
FLOUR = (255, 255, 255)
CRUST = (205, 126, 48)
CRUST_D = (160, 84, 30)
CRUST_L = (238, 171, 82)
GLOW = (110, 240, 230)
PINK = (244, 150, 140)
RED = (205, 70, 60)
GREEN = (96, 160, 90)
YELLOW = (250, 196, 70)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(W, int(x1))
        y0, y1 = max(0, int(y0)), min(H, int(y1))
        row = bytes(c) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            if not 0 <= y < H:
                continue
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y + 1, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], y, xs[i + 1], y + 1, c)

    def line(self, x1, y1, x2, y2, w, c):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)

    def arc(self, cx, cy, r, a0, a1, w, c):
        steps = 90
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], w, c)
            prev = p


# tiny 5x7 bitmap font, only the glyphs the caption needs
FONT = {
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


def draw_text(cv, text, cx, y, scale, c):
    width = len(text) * 6 * scale - scale
    x = cx - width // 2
    for ch in text:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    cv.rect(x + gx * scale, y + gy * scale,
                            x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


def draw():
    cv = Canvas()
    # --- warm kitchen -------------------------------------------------
    cv.rect(0, 0, W, H, WALL)
    for y in range(0, 800, 128):          # tile grout
        cv.rect(0, y, W, y + 5, TILE)
    for x in range(0, W, 170):
        cv.rect(x, 0, x + 5, 800, TILE)
    # window, left
    cv.rrect(52, 70, 252, 330, 18, WOOD_D)
    cv.rrect(72, 90, 232, 310, 12, (174, 222, 235))
    cv.circle(180, 150, 34, YELLOW)
    cv.ellipse(120, 300, 90, 42, GREEN)
    cv.ellipse(215, 315, 70, 34, (74, 138, 76))
    cv.rect(146, 90, 158, 310, WOOD_D)
    cv.rect(72, 194, 232, 206, WOOD_D)
    # shelf with jars, right
    cv.rect(756, 238, 986, 258, WOOD)
    for jx, jc in ((782, RED), (852, YELLOW), (922, TEAL)):
        cv.rrect(jx, 158, jx + 52, 238, 10, jc)
        cv.rect(jx + 6, 142, jx + 46, 160, WOOD_D)
        cv.rrect(jx + 10, 188, jx + 42, 222, 6, CREAM)
    # hanging utensils
    cv.line(830, 300, 830, 380, 10, STEEL)
    cv.ellipse(830, 408, 26, 34, STEEL)
    cv.line(916, 300, 916, 372, 10, STEEL)
    cv.rect(894, 372, 938, 430, STEEL)
    # counter
    cv.rect(0, 800, W, 852, WOOD)
    cv.rect(0, 852, W, H, WOOD_D)
    for x in (90, 360, 640, 880):
        cv.rrect(x, 876, x + 110, 950, 10, (92, 52, 30))
    # flour sack + bowl on counter
    cv.poly([(96, 800), (112, 706), (196, 706), (214, 800)], CREAM)
    cv.rect(112, 706, 196, 736, (226, 196, 150))
    cv.circle(154, 770, 26, FLOUR)
    cv.ellipse(862, 792, 92, 30, RED)
    cv.poly([(772, 792), (952, 792), (916, 838), (808, 838)], RED)
    cv.ellipse(862, 784, 74, 20, FLOUR)

    # --- arms (behind board, in front of wall) ------------------------
    cv.line(368, 700, 252, 420, 54, TEAL_D)     # left arm up
    cv.line(656, 700, 792, 392, 54, TEAL_D)     # right arm up
    cv.circle(252, 414, 40, TEAL)
    cv.circle(792, 386, 40, TEAL)

    # --- robot body + apron -------------------------------------------
    cv.rrect(348, 648, 676, 884, 56, TEAL)
    cv.rrect(348, 648, 676, 700, 40, TEAL_D)
    cv.poly([(408, 676), (616, 676), (656, 884), (368, 884)], WHITE)  # apron
    cv.line(408, 676, 462, 610, 16, WHITE)
    cv.line(616, 676, 562, 610, 16, WHITE)
    cv.rrect(452, 778, 572, 856, 14, (238, 230, 214))   # apron pocket
    cv.circle(512, 716, 17, RED)                        # heart-ish button
    cv.circle(496, 706, 12, RED)
    cv.circle(528, 706, 12, RED)
    # flour dust all over the apron
    for fx, fy, fr in ((430, 730, 30), (600, 748, 24), (512, 826, 34),
                       (414, 838, 22), (622, 846, 26), (470, 690, 16)):
        cv.ellipse(fx, fy, fr, fr * 0.62, FLOUR)

    # --- head ----------------------------------------------------------
    cv.circle(330, 540, 34, TEAL_D)             # ear caps
    cv.circle(694, 540, 34, TEAL_D)
    cv.circle(330, 540, 16, YELLOW)
    cv.circle(694, 540, 16, YELLOW)
    cv.line(512, 452, 512, 404, 14, TEAL_D)     # antenna (bent by pride)
    cv.line(512, 404, 556, 382, 14, TEAL_D)
    cv.circle(564, 380, 20, RED)
    cv.rrect(330, 448, 694, 668, 72, STEEL)
    cv.rrect(356, 474, 668, 642, 56, (232, 246, 244))
    # one big glowing eye, squinting with pride: lid pressed down over it
    cv.circle(512, 548, 86, TEAL_D)
    cv.circle(512, 548, 74, GLOW)
    cv.circle(512, 556, 38, DARK)
    cv.circle(528, 538, 13, WHITE)
    cv.poly([(420, 470), (604, 470), (604, 528), (512, 556), (420, 528)],
            (232, 246, 244))                    # lowered eyelid
    cv.arc(512, 548, 84, 195, 345, 13, TEAL_D)  # squint line
    # proud little smile + blush
    cv.arc(512, 622, 30, 25, 155, 10, DARK)
    cv.ellipse(406, 600, 30, 16, PINK)
    cv.ellipse(618, 600, 30, 16, PINK)
    # flour dusted across the face
    for fx, fy, fr in ((392, 500, 34), (636, 492, 28), (452, 626, 26),
                       (596, 632, 30), (512, 482, 20), (368, 574, 20)):
        cv.ellipse(fx, fy, fr, fr * 0.6, FLOUR)
    # chef hat, squashed sideways
    cv.ellipse(430, 448, 92, 52, WHITE)
    cv.ellipse(512, 424, 84, 58, WHITE)
    cv.ellipse(592, 450, 74, 46, WHITE)
    cv.rect(404, 448, 620, 486, WHITE)
    cv.rect(404, 474, 620, 486, (226, 220, 205))

    # --- board, tilted, loaf sliding toward the low end ---------------
    cv.poly([(168, 392), (856, 318), (872, 356), (184, 430)], WOOD)
    cv.poly([(184, 430), (872, 356), (872, 372), (184, 446)], WOOD_D)
    cv.circle(252, 398, 34, TEAL)               # hands gripping board
    cv.circle(792, 370, 34, TEAL)
    for hx, hy in ((228, 382), (252, 376), (276, 380),
                   (768, 354), (792, 348), (816, 352)):
        cv.circle(hx, hy, 15, TEAL)

    # --- the hilariously lopsided loaf --------------------------------
    # main mass leaning right, sagging bulge drooping over the board edge
    cv.ellipse(520, 286, 272, 122, CRUST_D)     # dark baked rim
    cv.ellipse(520, 262, 268, 130, CRUST)
    cv.ellipse(742, 292, 128, 104, CRUST)       # heavy drooping end
    cv.ellipse(300, 292, 104, 78, CRUST)        # skinny tail end
    cv.ellipse(510, 232, 236, 104, CRUST_L)
    cv.ellipse(724, 264, 104, 78, CRUST_L)
    cv.ellipse(818, 378, 64, 58, CRUST)         # bulge spilling past board
    cv.ellipse(818, 362, 48, 38, CRUST_L)
    # flour dusting on top + score marks
    for fx, fy, fr in ((420, 178, 52), (566, 162, 58), (688, 200, 42),
                       (330, 226, 32)):
        cv.ellipse(fx, fy, fr, fr * 0.4, (255, 242, 218))
    for sx, sy in ((400, 232), (512, 214), (624, 226)):
        cv.line(sx - 38, sy + 14, sx + 38, sy - 14, 17, CRUST_D)
        cv.line(sx - 34, sy + 8, sx + 34, sy - 18, 9, (255, 236, 200))
    # fresh-baked steam curls rising off the crust
    for sx, sy in ((452, 128), (566, 112), (664, 136)):
        cv.arc(sx, sy, 22, 200, 340, 9, WHITE)
        cv.arc(sx + 8, sy - 34, 16, 20, 170, 8, (255, 248, 232))
    # motion / wobble marks: it is about to slide
    for mx, my in ((872, 250), (898, 300), (866, 200)):
        cv.arc(mx, my, 26, -60, 60, 9, RED)
    cv.line(150, 330, 196, 318, 9, RED)
    cv.line(142, 366, 192, 356, 9, RED)
    # flour puffs in the air
    for fx, fy, fr in ((210, 520, 26), (820, 520, 30), (742, 620, 20),
                       (268, 640, 18), (872, 660, 22), (150, 660, 20)):
        cv.circle(fx, fy, fr, FLOUR)
        cv.circle(fx + fr, fy + 8, fr * 0.66, FLOUR)
        cv.circle(fx - fr, fy + 10, fr * 0.6, FLOUR)

    # celebratory sparkles around the hoisted loaf
    for px, py in ((196, 168), (848, 150), (512, 74), (116, 262), (928, 452)):
        cv.line(px - 18, py, px + 18, py, 7, YELLOW)
        cv.line(px, py - 18, px, py + 18, 7, YELLOW)
        cv.circle(px, py, 6, WHITE)
    # --- caption --------------------------------------------------------
    cv.rrect(212, 922, 812, 1002, 20, DARK)
    draw_text(cv, "LOAF ACHIEVED.", 512, 940, 6, YELLOW)
    return cv


def encode_png(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = encode_png(draw())
    assert len(data) <= 1024 * 1024, f"PNG too large: {len(data)} bytes"
    for out_dir in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(out_dir, exist_ok=True)
            path = os.path.join(out_dir, "entry.png")
            with open(path, "wb") as fh:
                fh.write(data)
            print(f"wrote {path} ({len(data)} bytes, {W}x{H})")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.png to /output or ./output")


if __name__ == "__main__":
    main()
