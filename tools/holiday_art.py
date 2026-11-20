#!/usr/bin/env python3
"""Bake the feast-day miniatures. Pillow is needed only when rebuilding art."""

import gzip
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

WIDTH, HEIGHT, SCALE = 37, 38, 4
BASE = (37, 35, 43)
SNOW, GOLD = "#fff8ea", "#ffd070"
STARS = [(random.Random(i).uniform(1, 36), random.Random(i + 90).uniform(1, 23)) for i in range(24)]


class Canvas:
    def __init__(self):
        self.image = Image.new("RGB", (WIDTH * SCALE, HEIGHT * SCALE), BASE)
        self.pen = ImageDraw.Draw(self.image)

    def coords(self, points):
        return [(round(x * SCALE), round(y * SCALE)) for x, y in points]

    def polygon(self, points, fill):
        self.pen.polygon(self.coords(points), fill=fill)

    def line(self, points, fill, width=0.6):
        self.pen.line(
            self.coords(points), fill=fill, width=max(1, round(width * SCALE)), joint="curve"
        )

    def oval(self, x, y, rx, ry, fill):
        self.pen.ellipse(self.coords([(x - rx, y - ry), (x + rx, y + ry)]), fill=fill)

    def star(self, x, y, size, fill):
        points = []
        for i in range(8):
            theta = i * math.pi / 4
            r = size * (0.24 if i % 2 else 1)
            points.append((x + r * math.sin(theta), y + r * math.cos(theta)))
        self.polygon(points, fill)

    def sky(self, phase):
        for i, (x, y) in enumerate(STARS[:17]):
            self.oval(x, y, 0.32, 0.32, "#b09eb8" if math.cos(phase + i) > 0.2 else "#5e536a")

    def hills(self, y, depth, color, shift=0):
        points = [
            (x, y + depth * math.sin(0.16 * x + shift) + 0.7 * math.cos(0.39 * x + shift))
            for x in range(WIDTH + 1)
        ]
        self.polygon(points + [(WIDTH, HEIGHT), (0, HEIGHT)], color)

    def ansi(self):
        img = self.image.resize((WIDTH, HEIGHT), Image.Resampling.BOX)
        pixels = img.load()

        def rgb(pixel):
            return ";".join(map(str, pixel))

        rows = []
        for y in range(0, HEIGHT, 2):
            row, previous = [], None
            for x in range(WIDTH):
                top, bottom = pixels[x, y], pixels[x, y + 1]
                if top == bottom == BASE:
                    sgr, char = "\x1b[0m", " "
                elif bottom == BASE:
                    sgr, char = f"\x1b[38;2;{rgb(top)};49m", "▀"
                elif top == BASE:
                    sgr, char = f"\x1b[38;2;{rgb(bottom)};49m", "▄"
                else:
                    sgr, char = f"\x1b[38;2;{rgb(top)};48;2;{rgb(bottom)}m", "▀"
                if sgr != previous:
                    row.append(sgr)
                    previous = sgr
                row.append(char)
            rows.append("".join(row) + "\x1b[0m")
        return "\n".join(rows)


def easter(c, ph):
    # Morning light spills over the ridge and into the mouth of the empty tomb.
    x, y = 23, 17 + 2.4 * math.cos(ph + 1.3)
    for i in range(15):
        a = i * math.tau / 15 + 0.09 * math.sin(ph)
        outer = 12.8 + 1.9 * math.sin(ph + i * 1.5)
        c.line(
            [
                (x + 8 * math.cos(a), y + 8 * math.sin(a)),
                (x + outer * math.cos(a), y + outer * math.sin(a)),
            ],
            GOLD,
            0.8,
        )
    for r, col in [(8.6, "#765334"), (7.3, "#bd8b40"), (6.4, GOLD), (5.3, SNOW)]:
        c.oval(x, y, r, r, col)
    c.hills(23, 3, "#a67b45", 0.2)
    c.hills(26, 2.2, "#e8ba70", 1.8)
    c.hills(30, 2.6, "#564339", 2.9)
    c.oval(11, 29, 8.3, 7, "#c89a64")
    c.oval(11.8, 29.3, 5.1, 5.3, "#413132")
    c.oval(5.2, 30.4, 3.5, 4.2, "#887056")
    c.hills(33.2, 1.0, "#44363a")
    c.line([(10, 32), (13, 31.1), (14.5, 31.7), (17.1, 31.4)], SNOW, 1)


def christmas(c, ph):
    # Snow behind a fir, with red garlands and a bright star at the tip.
    c.hills(31.7, 1.4, "#637e86")
    c.hills(33, 1.5, SNOW)
    for i, (x, y) in enumerate(STARS):
        yy = (y * 1.7 + ph / math.tau * 38) % 38
        xx = (x + 1.2 * math.sin(ph + i)) % WIDTH
        c.oval(xx, yy, 0.45, 0.52, SNOW)
    c.polygon([(17, 27), (20, 27), (20, 33), (17, 33)], "#795848")
    for tip, floor, spread in [(16, 30.6, 12.6), (11.3, 24.5, 10.1), (5.6, 18.5, 7.4)]:
        c.polygon(
            [
                (18.5, tip),
                (18.5 + spread, floor - 1),
                (22, floor + 0.6),
                (16, floor),
                (18.5 - spread, floor - 0.6),
            ],
            "#33775a",
        )
        c.polygon(
            [(18.5, tip), (18.5 - spread, floor - 0.6), (16, floor), (18.7, floor - 2.2)], "#65b286"
        )
        c.line([(18.4, tip + 0.5), (17, tip + 3), (15.7, tip + 4.4)], "#d9f1dd", 0.65)
    for points in [
        [(14, 15), (17.7, 16.2), (21.7, 15.3)],
        [(11, 21), (16, 22.5), (20.5, 22.3), (25, 20.2)],
        [(9, 27), (15.2, 28.3), (22.5, 27.8), (27, 25.8)],
    ]:
        c.line(points, "#e64755", 1.1)
    for i, (x, y) in enumerate(
        [(17, 13), (21, 18), (15.6, 20.4), (22, 24.8), (12.4, 25.5), (18.4, 27.2)]
    ):
        c.oval(x, y, 0.8, 0.9, "#fff9ed" if math.sin(ph + i) > 0.8 else "#ff7681")
    c.star(18.5, 5.2, 3.2 + 0.45 * math.sin(ph), SNOW)


def epiphany(c, ph):
    c.sky(ph)
    x, y = 22 + 3.0 * math.sin(ph), 8.5 + 0.8 * math.cos(ph)
    c.line([(4, 16), (10, 15), (16, 12.7), (x, y)], "#81709d", 1)
    c.line([(11, 15.4), (17, 13), (x, y)], GOLD, 0.75)
    c.star(x, y, 5 + 0.6 * math.sin(ph), GOLD)
    c.star(x, y, 2.7, SNOW)
    c.hills(25, 3, "#786086", 0.4)
    c.hills(29, 2.6, "#b99870", 2)
    c.hills(33, 2, "#5f4d59", 0.7)
    for i, col in enumerate(("#e6c693", "#cf9b85", "#bc9bdd")):
        px = 8 + i * 4.2
        py = 27 + math.sin(i * 1.6)
        c.oval(px, py, 0.65, 0.8, GOLD)
        c.polygon([(px, py + 0.7), (px + 1.55, py + 4), (px - 1.25, py + 4)], col)


def ash_wednesday(c, ph):
    for i, (x, y) in enumerate(STARS):
        t = (y / 25 + ph / math.tau) % 1
        px = 18 + (x - 18) * (0.2 + t * 0.9) + 1.8 * math.sin(2 * math.pi * t + i)
        c.oval(px, 26 - t * 22, 0.35 + 0.22 * t, 0.47, "#b8acbf" if i % 3 else "#74687f")
    c.oval(18.5, 26.7, 10.5, 2.3, "#dad0d9")
    c.polygon([(8, 26.6), (29, 26.6), (25, 31), (21, 33), (15, 33), (11, 31)], "#82708d")
    c.oval(18.5, 26.5, 9.6, 1.45, "#514958")
    c.line([(10, 28.3), (15, 30), (22, 30), (27, 28.5)], "#c0a6d3", 0.8)
    c.line([(15.2, 33.3), (21.1, 33.3)], "#d6bfda", 1)


def palm_sunday(c, ph):
    c.sky(ph)
    for side, h, base in [(-1, 24, 17.5), (1, 28, 16)]:
        sway = 1.45 * math.sin(ph + 0.7 * side)

        def stem(t, base=base, side=side, sway=sway, h=h):
            return base + side * (4 * t + 7 * t * t) + sway * t, 33 - h * t

        c.line([stem(i / 12) for i in range(13)], GOLD, 0.9)
        for i in range(1, 9):
            t = i / 10
            x, y = stem(t)
            length = 6.4 * math.sin(t * 2.7) + 1
            for direction in (-1, 1):
                dx = (direction * 0.85 + side * 0.16) * length
                c.polygon(
                    [
                        (x, y),
                        (x + 0.63 * dx, y - 0.51 * length),
                        (x + dx, y - length - 1),
                        (x + 0.3 * dx, y - 0.75 * length),
                    ],
                    "#7fc798" if direction < 0 else "#43976e",
                )


def good_friday(c, ph):
    c.sky(ph)
    x, y = 18.5, 15
    for r, col in [(8.1, "#68404a"), (7.15, "#a64a56"), (6.4, "#e07173")]:
        c.oval(x, y, r, r, col)
    c.oval(x + 0.8 * math.sin(ph), y - 0.7, 6, 6, "#29232d")
    for i in range(3):
        shift = 2.5 * math.sin(ph + i)
        c.line(
            [(2 + shift, 18 + i * 2), (10 + shift, 17 + i * 2), (19 + shift, 18 + i * 2)],
            "#69444e",
            0.7,
        )
    c.hills(25, 2.8, "#6e414c", 0.1)
    c.hills(30, 3.5, "#41303b", 1.9)


def ascension(c, ph):
    for i in range(7):
        x = 18 + (i - 3) * 2.1
        c.line([(18 + (i - 3) * 3.2, 28), (x, 8.5 + 1.4 * math.sin(ph + i))], "#7c9b9e", 0.6)
    c.star(18.3, 8.4 - 2.3 * math.sin(ph), 4.5, GOLD)
    c.star(18.3, 8.4 - 2.3 * math.sin(ph), 2.3, SNOW)
    for x, y, r in [(3, 29, 6), (9, 26, 5), (14, 29, 5), (23, 29, 4.5), (28, 25, 6), (34, 28, 6)]:
        dx = 1.5 * math.sin(ph + x * 0.1)
        c.oval(x + dx, y, r, r * 0.64, "#a7d0d3")
        c.oval(x + dx, y - 0.9, r * 0.83, r * 0.48, SNOW)


def flame(c, x, y, height, ph):
    sway = math.sin(ph) * height * 0.18
    for scale, ink in [(1, "#c75455"), (0.73, "#fc984f"), (0.44, GOLD), (0.20, SNOW)]:
        h = height * scale
        c.polygon(
            [
                (x, y),
                (x - h * 0.24, y - h * 0.16),
                (x - h * 0.26, y - h * 0.42),
                (x - h * 0.11 + sway * 0.4, y - h * 0.66),
                (x + sway * scale, y - h),
                (x + h * 0.12 + sway * 0.25, y - h * 0.65),
                (x + h * 0.27, y - h * 0.4),
                (x + h * 0.22, y - h * 0.12),
            ],
            ink,
        )


def pentecost(c, ph):
    for i, (x, y) in enumerate(STARS[:15]):
        t = (ph / math.tau + y / 24) % 1
        c.oval(x, 30 - t * 26, 0.38, 0.55, "#d99163" if i % 2 else GOLD)
    for i, (x, y, h) in enumerate([(8.3, 29, 13), (28, 29, 14), (18.4, 32, 23)]):
        flame(c, x, y, h + math.sin(ph + i), ph + 1.6 * i)


def all_saints(c, ph):
    c.sky(ph)
    for i, (x, base, h) in enumerate(
        [(5, 28, 6), (31, 28, 7), (11, 32, 11), (25, 32, 10), (18, 34, 15)]
    ):
        y = base - h
        c.oval(x, base, 2.7, 0.9, "#5e4860")
        c.polygon([(x - 1.5, y), (x + 1.5, y), (x + 1.5, base), (x - 1.5, base)], "#bb9ba9")
        c.line([(x - 1, y + 0.6), (x - 1, base - 0.7)], SNOW, 0.6)
        flame(c, x, y - 0.4, 4.8 + 0.45 * math.sin(ph + i), ph + i)


SCENES = {
    "easter": easter,
    "christmas": christmas,
    "epiphany": epiphany,
    "ash-wednesday": ash_wednesday,
    "palm-sunday": palm_sunday,
    "good-friday": good_friday,
    "ascension": ascension,
    "pentecost": pentecost,
    "all-saints": all_saints,
}


def main():
    out = Path(__file__).resolve().parents[1] / "assets" / "holidays"
    out.mkdir(exist_ok=True)
    for name, draw in SCENES.items():
        frames = []
        for i in range(48):
            c = Canvas()
            draw(c, math.tau * i / 48)
            frames.append(c.ansi())
        (out / (name + ".gz")).write_bytes(
            gzip.compress(("\n\x1e\n".join(frames) + "\n").encode(), mtime=0)
        )


if __name__ == "__main__":
    main()
