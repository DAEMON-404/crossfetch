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


def waving_flag(c, ph, saltire):
    """Sample the flag's design in fabric coordinates, then bend and light it."""
    x0, y0, width, height = 4, 8, 31, 18.6
    white = (250, 250, 249)
    colour = (0, 94, 184) if saltire else (206, 17, 36)
    c.line([(x0 - 0.65, 4.8), (x0 - 0.65, 34)], "#8d806b", 1.15)
    c.line([(x0 - 0.95, 5.2), (x0 - 0.95, 33.7)], "#dbbd87", 0.35)
    c.oval(x0 - 0.65, 4.3, 0.9, 0.95, GOLD)
    pixels = c.image.load()
    for ix in range(math.ceil(x0 * SCALE), math.floor((x0 + width) * SCALE)):
        x = (ix + 0.5) / SCALE - x0
        u = x / width
        angle = math.tau * 1.2 * u - ph
        fall = 0.85 * math.sin(math.pi * u)
        wave = 2.25 * u * math.sin(angle) + 0.5 * u * math.sin(2 * angle)
        top = y0 + fall + wave
        span = height * (1 - 0.07 * u * (1 + math.cos(angle)) / 2)
        light = 0.91 + 0.09 * math.cos(angle - 0.45)
        for iy in range(math.ceil(top * SCALE), math.floor((top + span) * SCALE)):
            v = ((iy + 0.5) / SCALE - top) / span
            if saltire:
                distance = min(abs(v - u), abs(v - (1 - u)))
                ink = white if distance < 0.11 else colour
            else:
                # Arms have the same physical width on the rectangular field.
                cross = abs(x - width / 2) < height / 10 or abs(v - 0.5) < 0.1
                ink = colour if cross else white
            pixels[ix, iy] = tuple(round(channel * light) for channel in ink)


def st_andrew(c, ph):
    waving_flag(c, ph, saltire=True)


def st_george(c, ph):
    waving_flag(c, ph, saltire=False)


def saint(c, ph):
    # A votive lamp, its flame visible through the glass.
    c.sky(ph)
    c.oval(18.5, 22, 8.7 + 0.4 * math.sin(ph), 9, "#4c3c37")
    c.line([(15.2, 8.7), (15.8, 5.8), (18.5, 4.3), (21.2, 5.8), (21.8, 8.7)], GOLD, 0.8)
    c.polygon([(10.3, 13), (15, 8.8), (22, 8.8), (26.7, 13)], "#bb9567")
    c.polygon([(12, 14.1), (25, 14.1), (23.3, 28.3), (13.7, 28.3)], "#655547")
    c.line([(10.5, 13.3), (26.5, 13.3)], GOLD, 1)
    flame(c, 18.6, 25.5, 8 + 0.6 * math.sin(ph), ph)
    for x, end in ((12, 13.7), (25, 23.3)):
        c.line([(x, 14.2), (end, 28)], "#dfc38e", 0.85)
    c.polygon([(13.6, 27.8), (23.4, 27.8), (25.4, 30.3), (11.6, 30.3)], "#bb9567")
    c.line([(11.8, 30.6), (25.2, 30.6)], GOLD, 0.75)


def marian(c, ph):
    # Stella Maris: a white star over blue water and its moving reflection.
    c.sky(ph)
    c.star(18.5, 12.8, 8.6 + 0.55 * math.cos(ph), "#689ecf")
    c.star(18.5, 12.8, 6.2 + 0.45 * math.cos(ph), SNOW)
    c.star(18.5, 12.8, 3.1, GOLD)
    for row, ink in ((22, "#425a79"), (25, "#587faa"), (28, "#70a3c9"), (31, "#496f94")):
        points = [(x, row + 0.65 * math.sin(x * 0.31 + ph + row)) for x in range(3, 35)]
        c.line(points, ink, 0.85)
        radius = (35 - row) * 0.35
        c.line(
            [(18 - radius, row + 0.1), (18 + radius, row - 0.15)],
            SNOW if row == 22 else "#b0c8d4",
            0.65,
        )


def martyr(c, ph):
    # A martyr's palm against a deep red field of moving light.
    c.oval(18.6, 19.2, 10, 10, "#603a42")
    c.oval(18.6, 19.2, 7.2, 7.2, "#82434a")
    c.line([(9, 32), (14, 23), (19, 16), (24.5, 9), (28, 5.5)], "#ffda8e", 1.05)
    for i in range(7):
        x, y = 12.3 + 1.94 * i, 26.5 - 2.8 * i
        sway = 0.65 * math.sin(ph + i * 0.36)
        span = 4 + 2.3 * math.sin((i + 1) * 0.42)
        c.polygon(
            [(x, y), (x - 2.4, y - 2.4), (x - 3.1 + sway, y - span - 2), (x - 0.4, y - 3.7)], GOLD
        )
        c.polygon(
            [
                (x + 0.5, y - 0.5),
                (x + 2.8, y - 2.7),
                (x + span + sway, y - 3.7),
                (x + 2.8, y - 0.5),
            ],
            "#df9b58",
        )


def apostle(c, ph):
    # A fishing boat, with the mast and sail moving with the hull.
    c.sky(ph)
    c.star(27, 7.5, 2 + 0.25 * math.cos(ph), GOLD)
    bob = 0.75 * math.sin(ph)
    c.polygon([(16.8, 8.3 + bob), (16.8, 22.4 + bob), (6.2, 21 + bob)], "#e7cea0")
    c.polygon([(18.3, 10 + bob), (27.2, 21.4 + bob), (18.3, 22.4 + bob)], SNOW)
    c.line([(17.5, 7.3 + bob), (17.5, 25 + bob)], "#b88656", 0.7)
    c.polygon(
        [
            (4.5, 23.2 + bob),
            (13, 25 + bob),
            (24, 25 + bob),
            (31.6, 22.6 + bob),
            (27, 28.4 + bob),
            (12, 29 + bob),
            (7.4, 26.4 + bob),
        ],
        "#a9784d",
    )
    c.line([(5.3, 23.3 + bob), (13, 25 + bob), (24, 25 + bob), (31.3, 22.9 + bob)], GOLD, 0.75)
    for y, col in ((29, "#50858e"), (32, "#91c3c7")):
        c.line([(x, y + 0.75 * math.sin(x * 0.46 + ph + y)) for x in range(3, 34)], col, 0.75)


def bishop(c, ph):
    # Pastoral staff and a small clasped Gospel book.
    c.sky(ph)
    staff = [
        (14, 32),
        (14, 13),
        (13.5, 9),
        (14.8, 6.7),
        (17.7, 5.1),
        (20.8, 6.1),
        (22.3, 8.7),
        (21.8, 11.7),
        (20.2, 13),
        (18.1, 12.4),
        (17.5, 10.6),
    ]
    c.line(staff, "#896449", 2.3)
    c.line(staff, GOLD, 1.35)
    c.star(18.2, 5.4, 1.25 + 0.45 * math.sin(ph), SNOW)
    c.polygon([(18.8, 20.6), (28, 18.7), (28.8, 28.8), (19.6, 31)], "#d7be98")
    c.polygon([(18, 19.9), (27.4, 18.1), (28.1, 27.2), (18.9, 29.8)], "#796582")
    c.line([(20, 20.1), (20.8, 28.3)], "#c4a7db", 0.65)
    c.line([(25, 24.1), (28, 23.5)], GOLD, 0.9)


def monastic(c, ph):
    # A monastery window glowing at compline.
    c.sky(ph)
    c.oval(26.8, 8.6, 3.2, 3.2, "#e9dcbd")
    c.oval(28.2, 7.3, 2.8, 2.8, BASE)
    c.hills(27, 2.1, "#395248", 0.5)
    c.polygon([(6, 29), (6, 22), (15, 15), (23, 22), (23, 30)], "#667369")
    c.line([(4.5, 22.5), (14.9, 14.3), (24.6, 22.5)], "#9eac98", 1.1)
    c.polygon([(21, 29), (21, 15), (23, 12.8), (25.8, 15), (25.8, 30)], "#778278")
    c.polygon([(20.2, 15), (23.4, 9.9), (26.8, 15)], "#9ba58d")
    c.oval(15.1, 23, 1.6, 2.2, "#ffc578" if math.cos(ph) > -0.15 else "#e9ae69")
    c.line([(15.1, 21.3), (15.1, 24.7)], "#657066", 0.55)
    c.hills(30.8, 1.6, "#48624f", 1.2)


def feast(c, ph):
    # A swinging church bell. Its clapper lags behind the bronze body.
    c.sky(ph)
    swing = 0.17 * math.sin(ph)

    def bell_point(x, y):
        dx, dy = x - 18.5, y - 7.5
        return 18.5 + dx * math.cos(swing) - dy * math.sin(swing), 7.5 + dx * math.sin(
            swing
        ) + dy * math.cos(swing)

    def outline(coords):
        return [bell_point(x, y) for x, y in coords]

    c.line([(15.5, 7), (21.5, 7)], "#af967b", 1.2)
    c.polygon(
        outline(
            [
                (8.8, 26),
                (11.4, 22),
                (12.3, 15.5),
                (13.7, 11.4),
                (16.6, 9.2),
                (20.4, 9.2),
                (23.3, 11.4),
                (24.7, 15.5),
                (25.6, 22),
                (28.2, 26),
            ]
        ),
        "#c8955b",
    )
    c.line(outline([(13.7, 20), (14.2, 15.3), (15.6, 12.2), (17, 11.2)]), "#ffe2a1", 1)
    cx, cy = bell_point(18.5 - 1.7 * math.cos(ph), 27.2)
    c.oval(cx, cy, 1.7, 2.4, GOLD)
    c.line(outline([(8.5, 26), (13, 27), (24, 27), (28.5, 26)]), "#ffe0a0", 1.35)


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
    "st-andrew": st_andrew,
    "st-george": st_george,
    "saint": saint,
    "marian": marian,
    "martyr": martyr,
    "apostle": apostle,
    "bishop": bishop,
    "monastic": monastic,
    "feast": feast,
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
