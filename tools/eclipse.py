#!/usr/bin/env python3
"""Render the 37 by 19 Gruvpine solar eclipse as ANSI half-blocks.
With --frames, write one seamless loop separated by record separators.
"""
import math
import random
import sys

COLS, ROWS = 37, 19            # terminal cells; pixels are COLS x ROWS*2
CX, CY = 18.0, 18.0            # eclipse centre, in pixels
R = 8.3                        # moon radius
SS = 4                         # supersampling per axis

BASE = (0x25, 0x23, 0x2b)      # terminal background (kitty Gruvpine)
DISC = (0x17, 0x15, 0x1b)      # the moon: a shade under the background
RAMP = [                       # (intensity, colour)
    (0.00, BASE),
    (0.07, (0x4a, 0x3f, 0x5e)),    # iris, sunk deep
    (0.15, (0x8d, 0x76, 0xb0)),    # iris, sunk
    (0.24, (0xc4, 0xa7, 0xe7)),    # iris
    (0.36, (0xeb, 0x6f, 0x92)),    # love
    (0.50, (0xeb, 0xbc, 0xba)),    # rose
    (0.68, (0xe9, 0xb8, 0x6b)),    # gold
    (0.92, (0xff, 0xf4, 0xdc)),    # warm white
    (1.00, (0xff, 0xfa, 0xee)),
]
CUTOFF = 0.02                  # below this a pixel is left transparent

rng = random.Random(7)
# Corona streamers: (phase, lobes round the disc, strength). The phases come
# off the generator first and in this order — the still depends on it.
LOBES = [(rng.uniform(0, math.tau), k, a) for k, a in
         ((2, 0.30), (3, 0.22), (5, 0.34), (8, 0.34), (13, 0.30), (21, 0.22))]
# Drift per lobe, in whole turns of phase per loop: integers, so the loop
# closes exactly, and alternating sign, so broad lobes and fine rays slide
# past each other instead of the corona simply spinning.
DRIFT = (1, -1, 1, -2, 2, -3)
MUTED, DUST = (0x95, 0x8b, 0x97), (0x5e, 0x57, 0x64)
STARS = {}
while len(STARS) < 9:
    x, y = rng.randrange(COLS), rng.randrange(ROWS * 2)
    if math.hypot(x - CX, y - CY) > R + 8.5 and abs(x - CX) > 2:
        STARS[(x, y)] = rng.choice((MUTED, DUST, DUST))
# Twinkle: (blinks per loop, threshold), from a SEPARATE generator so adding it
# did not move a single star in the still.
_tw = random.Random(11)
TWINKLE = {xy: (_tw.choice((1, 2, 3)), _tw.uniform(-0.9, 0.5)) for xy in STARS}


def ramp(t):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(RAMP, RAMP[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return tuple(round(a + (b - a) * f) for a, b in zip(c0, c1))
    return RAMP[-1][1]


def corona(x, y, ph):
    """Light intensity 0..1 at a point outside the disc. ph = loop phase, radians."""
    dx, dy = x - CX, y - CY
    r = math.hypot(dx, dy)
    th = math.atan2(dy, dx)
    s = sum(a * math.sin(k * th + p + m * ph) for (p, k, a), m in zip(LOBES, DRIFT))
    breathe = 1.0 + 0.16 * math.sin(ph)
    length = (1.75 + 3.1 * max(0.0, s) ** 1.6) * breathe          # streamer reach
    d = max(0.0, r - R)
    i = 0.88 * math.exp(-d / length)
    i += 0.60 * math.exp(-d / 0.7)                                # the bright limb
    # The diamond ring: one bead of sun, travelling once round the limb.
    ba = -0.82 + ph
    bx, by = CX + (R + 0.3) * math.cos(ba), CY + (R + 0.3) * math.sin(ba)
    i += 1.4 * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / 3.2)
    return min(1.0, i)


def pixel(px, py, ph):
    """Returns an (r, g, b) tuple, or None for a transparent pixel."""
    cover = 0                       # subsamples inside the moon
    light = 0.0
    for sy in range(SS):
        for sx in range(SS):
            x = px + (sx + 0.5) / SS - 0.5
            y = py + (sy + 0.5) / SS - 0.5
            if math.hypot(x - CX, y - CY) < R:
                cover += 1
            else:
                light += corona(x, y, ph)
    n = SS * SS
    # No blending across the limb: a half-lit, half-moon pixel averages to a
    # grey fringe. Majority wins, so the edge stays a hard bright line.
    if cover * 2 > n:
        return DISC
    lit = light / (n - cover)
    if lit >= CUTOFF:
        return ramp(lit)
    if (px, py) in STARS:
        blinks, floor = TWINKLE[(px, py)]
        if math.cos(blinks * ph) >= floor:          # cos(0) = 1: all lit in the still
            return STARS[(px, py)]
    return None


def render(ph=0.0):
    out = []
    for row in range(ROWS):
        line, prev = [], None
        for col in range(COLS):
            top, bot = pixel(col, row * 2, ph), pixel(col, row * 2 + 1, ph)
            if top is None and bot is None:
                key, ch = ("", ""), " "
            elif bot is None:
                key, ch = ("38;2;%d;%d;%d" % top, "49"), "▀"
            elif top is None:
                key, ch = ("38;2;%d;%d;%d" % bot, "49"), "▄"
            else:
                key, ch = ("38;2;%d;%d;%d" % top, "48;2;%d;%d;%d" % bot), "▀"
            if key != prev:
                line.append("\x1b[0m" if key == ("", "") else "\x1b[%s;%sm" % key)
                prev = key
            line.append(ch)
        line.append("\x1b[0m")
        out.append("".join(line))
    return "\n".join(out)


def main(argv):
    if argv and argv[0] == "--frames":
        n = int(argv[1]) if len(argv) > 1 else 30
        frames = [render(math.tau * i / n) for i in range(n)]
        sys.stdout.write("\n\x1e\n".join(frames) + "\n")
    else:
        sys.stdout.write(render() + "\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    main(sys.argv[1:])
