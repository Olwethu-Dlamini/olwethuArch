#!/usr/bin/env python3
"""Draw the swaylock background: "Emelda my lala" over scattered hearts.

Usage: make-image.py [WIDTH HEIGHT]   (default 1920 1080, writes emelda.png next to this file)
"""
import math
import os
import random
import sys

import cairo

TEXT = "Emelda my lala"
FONT = "Noto Serif"
BG = (0x1d / 255, 0x20 / 255, 0x21 / 255)
TEXT_RGB = (0xfb / 255, 0xf1 / 255, 0xc7 / 255)
GLOW_RGB = (0xfb / 255, 0x49 / 255, 0x34 / 255)
# Gruvbox reds, pinks, purples and one orange
HEART_RGBS = [
    (0xfb / 255, 0x49 / 255, 0x34 / 255),
    (0xcc / 255, 0x24 / 255, 0x1d / 255),
    (0xd3 / 255, 0x86 / 255, 0x9b / 255),
    (0xb1 / 255, 0x62 / 255, 0x86 / 255),
    (0xfe / 255, 0x80 / 255, 0x19 / 255),
]
RING_R = 70 + 50   # swaylock indicator-radius plus a margin: keep the centre clear


def heart_path(cr, x, y, size):
    """Heart centred on (x, y), `size` pixels wide."""
    s = size / 2
    cr.move_to(x, y + s * 0.9)
    cr.curve_to(x - s * 1.2, y + s * 0.1, x - s * 0.9, y - s * 0.9, x, y - s * 0.35)
    cr.curve_to(x + s * 0.9, y - s * 0.9, x + s * 1.2, y + s * 0.1, x, y + s * 0.9)
    cr.close_path()


def draw_title(cr, x, y):
    """TEXT with a soft red glow, baseline at (x, y); font face and size already set on cr."""
    for r, a in ((10, 0.06), (6, 0.10), (3, 0.16)):
        for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            cr.move_to(x + dx, y + dy)
            cr.set_source_rgba(*GLOW_RGB, a)
            cr.show_text(TEXT)
    cr.move_to(x, y)
    cr.set_source_rgb(*TEXT_RGB)
    cr.show_text(TEXT)


def main():
    w, h = (int(a) for a in sys.argv[1:3]) if len(sys.argv) == 3 else (1920, 1080)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "emelda.png")
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    cr = cairo.Context(surface)
    cr.set_source_rgb(*BG)
    cr.paint()

    cr.select_font_face(FONT, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(min(w / 10, h / 6))
    ext = cr.text_extents(TEXT)
    tx = (w - ext.width) / 2 - ext.x_bearing
    ty = h * 0.27 - ext.y_bearing - ext.height / 2        # above the swaylock ring
    text_box = (tx - 30, ty + ext.y_bearing - 30, ext.width + 60, ext.height + 60)

    rng = random.Random(1405)
    placed = 0
    while placed < 140:
        size = rng.uniform(14, 70)
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        bx, by, bw, bh = text_box
        if bx - size < x < bx + bw + size and by - size < y < by + bh + size:
            continue
        if math.dist((x, y), (w / 2, h / 2)) < RING_R + size:
            continue
        heart_path(cr, x, y, size)
        cr.set_source_rgba(*rng.choice(HEART_RGBS), rng.uniform(0.35, 0.85))
        cr.fill()
        placed += 1

    draw_title(cr, tx, ty)
    surface.write_to_png(out)
    print(out)


if __name__ == "__main__":
    main()
