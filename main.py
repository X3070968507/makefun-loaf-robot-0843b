#!/usr/bin/env python3
"""A flour-dusted robot proudly hoists its first, very lopsided sourdough.

The picture is painted from flat geometric shapes into an RGB byte buffer
and encoded as a 1024x1024 PNG using only zlib/struct from the standard
library.  Output goes to /output/entry.png when that directory is writable,
otherwise to ./output/entry.png relative to the working directory.
"""

import math
import os
import struct
import zlib

SIZE = 1024

# Warm kitchen palette plus the robot's teal-and-steel colours.
WALL = (247, 203, 148)
GROUT = (232, 174, 116)
COUNTER = (150, 94, 54)
COUNTER_DARK = (105, 61, 34)
SKY = (168, 220, 236)
SUN = (252, 198, 74)
LEAF = (92, 154, 88)
TEAL = (38, 150, 154)
TEAL_DARK = (24, 102, 110)
STEEL = (198, 224, 222)
FACE = (234, 247, 244)
INK = (36, 40, 52)
PAPER = (255, 251, 242)
FLOUR = (255, 255, 255)
CRUST = (207, 128, 49)
CRUST_DARK = (158, 82, 29)
CRUST_LIGHT = (240, 174, 84)
CRUMB = (255, 238, 202)
GLOW = (112, 242, 228)
BLUSH = (245, 151, 140)
BERRY = (205, 70, 60)
GOLD = (250, 196, 70)


class Raster:
    """Minimal RGB canvas: every primitive paints whole scanline spans."""

    def __init__(self, width=SIZE, height=SIZE):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)

    def span(self, x_from, x_to, y, colour):
        """Paint one horizontal run, clipped to the canvas."""
        if not 0 <= y < self.height:
            return
        left = max(0, int(round(x_from)))
        right = min(self.width, int(round(x_to)))
        if right <= left:
            return
        start = (y * self.width + left) * 3
        self.pixels[start:start + (right - left) * 3] = bytes(colour) * (right - left)

    def box(self, x0, y0, x1, y1, colour):
        for y in range(int(y0), int(y1)):
            self.span(x0, x1, y, colour)

    def oval(self, cx, cy, radius_x, radius_y, colour):
        for y in range(int(cy - radius_y), int(cy + radius_y) + 1):
            fraction = (y - cy) / radius_y
            if abs(fraction) >= 1:
                continue
            half = radius_x * math.sqrt(1.0 - fraction * fraction)
            self.span(cx - half, cx + half, y, colour)

    def disc(self, cx, cy, radius, colour):
        self.oval(cx, cy, radius, radius, colour)

    def rounded_box(self, x0, y0, x1, y1, radius, colour):
        self.box(x0 + radius, y0, x1 - radius, y1, colour)
        self.box(x0, y0 + radius, x1, y1 - radius, colour)
        for cx, cy in ((x0 + radius, y0 + radius), (x1 - radius, y0 + radius),
                       (x0 + radius, y1 - radius), (x1 - radius, y1 - radius)):
            self.disc(cx, cy, radius, colour)

    def polygon(self, points, colour):
        """Even-odd scanline fill for a simple polygon."""
        top = max(0, int(min(p[1] for p in points)))
        bottom = min(self.height - 1, int(max(p[1] for p in points)))
        count = len(points)
        for y in range(top, bottom + 1):
            crossings = []
            for i in range(count):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % count]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    crossings.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            crossings.sort()
            for i in range(0, len(crossings) - 1, 2):
                self.span(crossings[i], crossings[i + 1], y, colour)

    def stroke(self, x1, y1, x2, y2, width, colour):
        """Thick line built from overlapping discs along the segment."""
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for i in range(steps + 1):
            t = i / steps
            self.disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, colour)

    def arc(self, cx, cy, radius, start_deg, end_deg, width, colour):
        previous = None
        for i in range(73):
            angle = math.radians(start_deg + (end_deg - start_deg) * i / 72)
            point = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))
            if previous is not None:
                self.stroke(previous[0], previous[1], point[0], point[1], width, colour)
            previous = point

    def blotch(self, cx, cy, radius, colour):
        """Irregular flour patch: a squashed oval with two satellite lobes."""
        self.oval(cx, cy, radius, radius * 0.58, colour)
        self.oval(cx - radius * 0.55, cy + radius * 0.18, radius * 0.55, radius * 0.34, colour)
        self.oval(cx + radius * 0.6, cy + radius * 0.12, radius * 0.5, radius * 0.3, colour)


# Compact 5x7 letterforms, just the characters the caption needs.
GLYPHS = {
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    " ": ("00000",) * 7,
}


def paint_caption(canvas, text, centre_x, top, scale, colour):
    total = len(text) * 6 * scale - scale
    cursor = centre_x - total // 2
    for character in text:
        for row_index, row in enumerate(GLYPHS[character]):
            for col_index, bit in enumerate(row):
                if bit == "1":
                    canvas.box(cursor + col_index * scale,
                               top + row_index * scale,
                               cursor + (col_index + 1) * scale,
                               top + (row_index + 1) * scale, colour)
        cursor += 6 * scale


def paint_kitchen(canvas):
    canvas.box(0, 0, SIZE, SIZE, WALL)
    # Offset brick-style tile courses on the back wall.
    for row, y in enumerate(range(0, 800, 112)):
        canvas.box(0, y, SIZE, y + 5, GROUT)
        offset = 85 if row % 2 else 0
        for x in range(offset, SIZE, 170):
            canvas.box(x, y, x + 5, y + 112, GROUT)

    # Window with morning sun and hills, upper left.
    canvas.rounded_box(48, 64, 256, 336, 18, COUNTER_DARK)
    canvas.rounded_box(68, 84, 236, 316, 12, SKY)
    canvas.disc(182, 148, 34, SUN)
    canvas.oval(118, 306, 92, 44, LEAF)
    canvas.oval(216, 320, 72, 34, (72, 134, 74))
    canvas.box(146, 84, 158, 316, COUNTER_DARK)
    canvas.box(68, 194, 236, 206, COUNTER_DARK)

    # Shelf of spice jars and hanging utensils, upper right.
    canvas.box(748, 240, 988, 260, COUNTER)
    for jar_x, jar_colour in ((776, BERRY), (848, GOLD), (920, TEAL)):
        canvas.rounded_box(jar_x, 160, jar_x + 52, 240, 10, jar_colour)
        canvas.box(jar_x + 6, 144, jar_x + 46, 162, COUNTER_DARK)
        canvas.rounded_box(jar_x + 10, 190, jar_x + 42, 224, 6, (255, 227, 179))
    canvas.stroke(828, 304, 828, 382, 10, STEEL)
    canvas.oval(828, 410, 26, 34, STEEL)
    canvas.stroke(916, 304, 916, 374, 10, STEEL)
    canvas.box(894, 374, 938, 432, STEEL)

    # Worktop and cupboard fronts along the bottom.
    canvas.box(0, 800, SIZE, 854, COUNTER)
    canvas.box(0, 854, SIZE, SIZE, COUNTER_DARK)
    for door_x in (84, 356, 636, 876):
        canvas.rounded_box(door_x, 878, door_x + 108, 950, 10, (92, 52, 30))

    # Open flour sack on the left of the worktop, mixing bowl on the right.
    canvas.polygon([(92, 802), (110, 704), (198, 704), (216, 802)], (255, 227, 179))
    canvas.box(110, 704, 198, 736, (226, 196, 150))
    canvas.disc(154, 768, 27, FLOUR)
    canvas.oval(862, 794, 94, 30, BERRY)
    canvas.polygon([(770, 794), (954, 794), (916, 840), (808, 840)], BERRY)
    canvas.oval(862, 786, 76, 20, FLOUR)


def paint_robot(canvas):
    # Raised arms first, so the torso and board overlap their roots.
    canvas.stroke(372, 706, 246, 392, 54, TEAL_DARK)
    canvas.stroke(652, 706, 800, 448, 54, TEAL_DARK)
    canvas.disc(246, 386, 40, TEAL)
    canvas.disc(800, 442, 40, TEAL)

    # Rounded teal torso wearing a cream apron.
    canvas.rounded_box(348, 646, 676, 886, 56, TEAL)
    canvas.rounded_box(348, 646, 676, 702, 40, TEAL_DARK)
    canvas.polygon([(410, 676), (614, 676), (658, 886), (366, 886)], PAPER)
    canvas.stroke(410, 676, 464, 608, 16, PAPER)
    canvas.stroke(614, 676, 560, 608, 16, PAPER)
    canvas.rounded_box(454, 780, 570, 858, 14, (238, 230, 214))
    # Little red heart badge on the apron bib.
    canvas.disc(498, 708, 13, BERRY)
    canvas.disc(526, 708, 13, BERRY)
    canvas.polygon([(486, 714), (538, 714), (512, 748)], BERRY)
    # Flour dusted all over the apron.
    for fx, fy, fr in ((432, 736, 32), (600, 752, 25), (512, 830, 36),
                       (416, 842, 23), (622, 848, 27), (472, 692, 17)):
        canvas.blotch(fx, fy, fr, FLOUR)

    # Head: ear caps, a bent antenna, steel shell and pale face plate.
    canvas.disc(330, 542, 34, TEAL_DARK)
    canvas.disc(694, 542, 34, TEAL_DARK)
    canvas.disc(330, 542, 16, GOLD)
    canvas.disc(694, 542, 16, GOLD)
    canvas.stroke(512, 452, 512, 408, 14, TEAL_DARK)
    canvas.stroke(512, 408, 558, 386, 14, TEAL_DARK)
    canvas.disc(566, 384, 20, BERRY)
    canvas.rounded_box(330, 448, 694, 670, 72, STEEL)
    canvas.rounded_box(356, 474, 668, 644, 56, FACE)

    # One big glowing eye, lid pressed down in a proud squint.
    canvas.disc(512, 550, 86, TEAL_DARK)
    canvas.disc(512, 550, 74, GLOW)
    canvas.disc(512, 560, 38, INK)
    canvas.disc(529, 542, 13, FLOUR)
    canvas.polygon([(420, 470), (604, 470), (604, 530), (512, 560), (420, 530)], FACE)
    canvas.arc(512, 550, 84, 195, 345, 13, TEAL_DARK)
    # Smug little smile and blush cheeks.
    canvas.arc(512, 622, 30, 25, 155, 10, INK)
    canvas.oval(404, 602, 30, 16, BLUSH)
    canvas.oval(620, 602, 30, 16, BLUSH)
    # Flour smears across the face plate.
    for fx, fy, fr in ((394, 502, 35), (636, 494, 29), (450, 628, 27),
                       (596, 634, 31), (512, 484, 21), (368, 576, 21)):
        canvas.blotch(fx, fy, fr, FLOUR)

    # Squashed chef hat slipping sideways.
    canvas.oval(428, 450, 94, 52, PAPER)
    canvas.oval(512, 424, 86, 58, PAPER)
    canvas.oval(594, 452, 76, 46, PAPER)
    canvas.box(402, 448, 622, 488, PAPER)
    canvas.box(402, 476, 622, 488, (226, 220, 205))


def paint_board_and_loaf(canvas):
    # Golden sunburst rays behind the trophy loaf, peeking past its crust.
    for angle_deg in range(-165, 16, 18):
        angle = math.radians(angle_deg)
        canvas.stroke(512 + 300 * math.cos(angle), 272 + 150 * math.sin(angle),
                      512 + 368 * math.cos(angle), 272 + 196 * math.sin(angle),
                      13, GOLD)
    # Board tilted down toward the right; the loaf is sliding that way.
    canvas.polygon([(164, 348), (860, 424), (846, 464), (150, 388)], COUNTER)
    canvas.polygon([(150, 388), (846, 464), (846, 480), (150, 404)], COUNTER_DARK)
    # Hands gripping the board, fingers curled over the top edge.
    canvas.disc(246, 372, 34, TEAL)
    canvas.disc(800, 446, 34, TEAL)
    for hx, hy in ((222, 356), (246, 350), (270, 354),
                   (776, 430), (800, 424), (824, 428)):
        canvas.disc(hx, hy, 15, TEAL)

    # The lopsided loaf: skinny tail on the left, huge heavy end on the
    # right drooping and bulging past the board's low edge.
    canvas.oval(512, 302, 276, 124, CRUST_DARK)
    canvas.oval(512, 278, 272, 130, CRUST)
    canvas.oval(306, 306, 102, 76, CRUST)
    canvas.oval(736, 318, 130, 106, CRUST)
    canvas.oval(504, 246, 238, 104, CRUST_LIGHT)
    canvas.oval(720, 290, 106, 80, CRUST_LIGHT)
    canvas.oval(824, 430, 64, 58, CRUST)
    canvas.oval(824, 414, 48, 38, CRUST_LIGHT)
    # Flour dusting and three score marks along the top.
    for fx, fy, fr in ((416, 190, 54), (564, 174, 60), (688, 214, 44),
                       (330, 240, 33)):
        canvas.oval(fx, fy, fr, fr * 0.4, (255, 242, 218))
    for sx, sy in ((398, 246), (512, 228), (626, 242)):
        canvas.stroke(sx - 38, sy + 14, sx + 38, sy - 14, 17, CRUST_DARK)
        canvas.stroke(sx - 34, sy + 8, sx + 34, sy - 18, 9, CRUMB)

    # Steam curls off the fresh crust.
    for sx, sy in ((452, 140), (568, 124), (668, 150)):
        canvas.arc(sx, sy, 22, 200, 340, 9, FLOUR)
        canvas.arc(sx + 8, sy - 34, 16, 20, 170, 8, (255, 248, 232))
    # Wobble marks: one more tilt and it slides off.
    for mx, my in ((884, 300), (904, 356), (872, 244)):
        canvas.arc(mx, my, 26, -60, 60, 9, BERRY)
    canvas.stroke(140, 300, 188, 292, 9, BERRY)
    canvas.stroke(132, 338, 182, 330, 9, BERRY)


def paint_finish(canvas):
    # Flour puffs drifting in the air around the robot.
    for fx, fy, fr in ((206, 530, 26), (824, 560, 30), (748, 646, 20),
                       (264, 652, 18), (876, 684, 22), (146, 676, 20)):
        canvas.disc(fx, fy, fr, FLOUR)
        canvas.disc(fx + fr, fy + 8, fr * 0.66, FLOUR)
        canvas.disc(fx - fr, fy + 10, fr * 0.6, FLOUR)
    # Celebratory sparkles around the hoisted loaf.
    for px, py in ((188, 176), (852, 164), (512, 66), (108, 268), (934, 486)):
        canvas.stroke(px - 18, py, px + 18, py, 7, GOLD)
        canvas.stroke(px, py - 18, px, py + 18, 7, GOLD)
        canvas.disc(px, py, 6, FLOUR)
    # Caption banner across the cupboard fronts.
    canvas.rounded_box(216, 920, 808, 1002, 20, INK)
    paint_caption(canvas, "LOAF ACHIEVED", 512, 943, 6, GOLD)


def render():
    canvas = Raster()
    paint_kitchen(canvas)
    paint_robot(canvas)
    paint_board_and_loaf(canvas)
    paint_finish(canvas)
    return canvas


def png_bytes(canvas):
    """Encode the RGB buffer as PNG: IHDR, one zlib IDAT, IEND."""
    stride = canvas.width * 3
    raw = bytearray()
    for y in range(canvas.height):
        raw.append(0)  # filter type: none
        raw += canvas.pixels[y * stride:(y + 1) * stride]

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    if len(data) > 1024 * 1024:
        raise ValueError(f"PNG too large: {len(data)} bytes")
    for directory in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, "entry.png")
            with open(path, "wb") as handle:
                handle.write(data)
            print(f"wrote {path} ({len(data)} bytes, {SIZE}x{SIZE})")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.png to /output or ./output")


if __name__ == "__main__":
    main()
