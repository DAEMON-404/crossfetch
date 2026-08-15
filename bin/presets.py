#!/usr/bin/env python3
"""presets — named color palettes + color math for crossfetch.

The feature set is inspired by hyfetch's preset engine (named palettes,
HSL lightness adjustment, 8-bit fallback, terminal capability detection),
reimplemented from scratch here around Christian color symbolism: each
palette is drawn from the traditional colors of a feast, season or symbol
of the Western church rather than from a flag.

A preset is a list of RGB tuples. It can be painted two ways:
    gradient(colors, t)   smooth interpolation end to end (the poster look)
    banded(colors, t)     discrete stripes (the classic flag look)

Lightness (all HSL-based, like hyfetch's --c-set-l / --c-scale):
    set_lightness(rgb, l)     pin the HSL lightness of one color
    adjust(colors, ...)       apply set/scale across a whole preset

Terminal capability:
    detect_color_mode()       "rgb" | "8bit" | "ansi" from COLORTERM/TERM
    to_8bit(rgb)              nearest xterm-256 index (color cube + gray ramp)
    fg(rgb, mode) / bg(rgb, mode)   escape for a color in a given mode

Env:
    CROSS_PRESET       preset name, "random", or "#hex,#hex,..." literal list
    CROSS_COLOR_MODE   rgb | 8bit  (default: detect)
"""
from __future__ import annotations

import colorsys
import os
import random
import sys

__all__ = [
    "PRESETS", "resolve", "gradient", "banded", "adjust",
    "from_hex", "to_hex", "set_lightness", "lighten", "is_light",
    "detect_color_mode", "to_8bit", "fg", "bg", "default_lightness",
]


# ── the palettes ────────────────────────────────────────────────────────────
# Hex, not tuples, so the table reads like a swatch card. Every entry carries
# its symbolism in the comment — a palette nobody can explain is a palette
# nobody will pick.
PRESETS_HEX = {
    # The wreath: three violet candles and the rose one (Gaudete Sunday).
    "advent":       ["#4b2e83", "#5d3a9b", "#7c5295", "#d77fa1"],
    # Midnight over the fields, rising to the star.
    "bethlehem":    ["#0b1026", "#1b2a52", "#30437a", "#c9a227", "#f6e27a"],
    # The six days: light, sky, sea, earth, growing things.
    "creation":     ["#f6e27a", "#87ceeb", "#1b4f72", "#8b5e3c", "#4c9a2a"],
    # White and gold of the empty tomb, warmed by dawn.
    "easter":       ["#fffaf0", "#f6e27a", "#f5b7b1"],
    # Tongues of fire: ember red through flame orange to gold.
    "pentecost":    ["#8e1600", "#c62d1f", "#e25822", "#f6a21d"],
    # Ash gray into penitential violet.
    "lent":         ["#4a4a4a", "#6b5b95", "#4b2e83"],
    # Passion crimson against the wood of the cross.
    "holy-week":    ["#5c0a0a", "#8e1600", "#3b2f2f"],
    # Ordinary Time: the long green season.
    "ordinary":     ["#1e5631", "#4c9a2a", "#a3d977"],
    # Marian blue and white.
    "marian":       ["#1f4e9c", "#7fa8d9", "#ffffff"],
    # The gold and white of the Vatican flag.
    "vatican":      ["#f4d03f", "#fffaf0"],
    # Father, Son, Spirit — gold, ivory, flame.
    "trinity":      ["#c9a227", "#fffaf0", "#e25822"],
    # The fish: deep water up to shallows.
    "ichthys":      ["#0f3d3e", "#146c72", "#2ca6a4", "#9adcdb"],
}

# ── color primitives (tuples in, tuples out — the crossfetch idiom) ─────────
def from_hex(s: str) -> tuple[int, int, int]:
    """'#rrggbb' or '#rgb' → (r, g, b). Raises ValueError on anything else."""
    s = s.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"invalid hex color {s!r}")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb) -> str:
    return "#%02x%02x%02x" % tuple(rgb)


PRESETS = {name: [from_hex(h) for h in hexes]
           for name, hexes in PRESETS_HEX.items()}


def set_lightness(rgb, light: float):
    """Pin the HSL lightness of a color (0..1), keeping hue + saturation."""
    r, g, b = (v / 255.0 for v in rgb)
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    light = max(0.0, min(1.0, light))
    return tuple(round(v * 255.0) for v in colorsys.hls_to_rgb(h, light, s))


def lighten(rgb, mult: float):
    """Scale a color's channels by mult, redistributing overflow across the
    other channels rather than clipping — a pure clip shifts hue toward
    whichever channels saturated first."""
    r, g, b = (v * mult for v in rgb)
    m = max(r, g, b)
    if m <= 255.0:
        return (int(r), int(g), int(b))
    total = r + g + b
    if total >= 3 * 255.0:
        return (255, 255, 255)
    x = (3 * 255.0 - total) / (3 * m - total)
    gray = 255.0 - x * m
    return tuple(int(gray + x * v) for v in (r, g, b))


def is_light(rgb) -> bool:
    r, g, b = (v / 255.0 for v in rgb)
    return colorsys.rgb_to_hls(r, g, b)[1] > 0.5


def default_lightness(light_dark: str) -> float:
    """A sensible target for --c-set-l per background: up on a dark terminal,
    down on a light one, so an adjusted palette separates from the ground.
    crossfetch never applies this on its own — the shipped presets are
    hand-tuned — it is here for callers (and the wizard's suggestion)."""
    return 0.65 if light_dark == "dark" else 0.40


def adjust(colors, set_l: float | None = None, scale: float | None = None):
    """Apply one lightness adjustment across a whole preset. set_l wins over
    scale when both are given (mirrors hyfetch: --c-set-l beats --c-scale)."""
    if set_l is not None:
        return [set_lightness(c, set_l) for c in colors]
    if scale is not None:
        return [lighten(c, scale) for c in colors]
    return list(colors)


# ── painting ────────────────────────────────────────────────────────────────
def gradient(colors, t: float):
    """Sample a preset as a smooth gradient, t clamped to 0..1 end to end."""
    if len(colors) == 1:
        return colors[0]
    t = max(0.0, min(1.0, t))
    x = t * (len(colors) - 1)
    i = int(x)
    f = x - i
    a, b = colors[i], colors[min(i + 1, len(colors) - 1)]
    return tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))


def banded(colors, t: float):
    """Sample a preset as discrete equal stripes — the flag look."""
    t = max(0.0, min(1.0, t))
    i = min(int(t * len(colors)), len(colors) - 1)
    return colors[i]


# ── resolution (name / literal hex list / random) ───────────────────────────
def resolve(spec: str):
    """A preset spec → list of RGB tuples.

    Accepts a preset name, 'random', or a comma-separated literal hex list
    ('#8e1600,#f6a21d'). Raises ValueError naming the valid choices, so the
    CLI error is the documentation.
    """
    spec = (spec or "").strip()
    if "#" in spec:
        colors = [from_hex(p) for p in spec.split(",") if p.strip()]
        if len(colors) < 2:
            raise ValueError("a literal preset needs at least two hex colors")
        return colors
    key = spec.lower().replace("_", "-")
    if key == "random":
        return PRESETS[random.choice(sorted(PRESETS))]
    if key in PRESETS:
        return list(PRESETS[key])
    raise ValueError(
        f"unknown preset {spec!r} — available: {', '.join(sorted(PRESETS))}, "
        "random, or a literal '#hex,#hex,...' list")


# ── terminal capability ─────────────────────────────────────────────────────
def detect_color_mode() -> str:
    """rgb | 8bit | ansi, from the environment (COLORTERM, then TERM).

    The heuristic follows termenv's ColorProfile() — the same ladder hyfetch
    uses — trimmed to the Unix cases crossfetch runs on.
    """
    color_term = os.environ.get("COLORTERM", "").lower()
    term = os.environ.get("TERM", "")
    if color_term in ("truecolor", "24bit"):
        if term.startswith("screen") and os.environ.get("TERM_PROGRAM") != "tmux":
            return "8bit"
        return "rgb"
    if color_term in ("true", "yes"):
        return "8bit"
    if term == "xterm-kitty":
        return "rgb"
    if term == "linux":
        return "ansi"
    if "256color" in term:
        return "8bit"
    if "color" in term:
        return "8bit"
    if "ansi" in term:
        return "ansi"
    return "rgb"        # optimistic default: modern terminals overwhelmingly are


def to_8bit(rgb) -> int:
    """Nearest xterm-256 index — the 6x6x6 color cube, or the gray ramp when
    the channels are close enough that the cube's coarse steps would tint it."""
    r, g, b = rgb
    if max(r, g, b) - min(r, g, b) < 12:
        gray = (r + g + b) // 3
        if gray < 4:
            return 16               # cube black
        if gray > 246:
            return 231              # cube white
        return 232 + min(23, (gray - 8) // 10)
    def cube(v):
        return 0 if v < 48 else (1 if v < 115 else (v - 35) // 40)
    return 16 + 36 * cube(r) + 6 * cube(g) + cube(b)


def fg(rgb, mode: str = "rgb") -> str:
    if mode == "8bit":
        return f"\033[38;5;{to_8bit(rgb)}m"
    return f"\033[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m"


def bg(rgb, mode: str = "rgb") -> str:
    if mode == "8bit":
        return f"\033[48;5;{to_8bit(rgb)}m"
    return f"\033[48;2;{rgb[0]};{rgb[1]};{rgb[2]}m"


# ── swatch dump (crossfetch --list presets renders through this) ────────────
def swatch_line(name: str, colors, width: int = 4) -> str:
    """One preset as a labelled row of background swatches."""
    blocks = "".join(bg(c) + " " * width for c in colors)
    return f"  {name:<12}{blocks}\033[0m"


def dump(stream=None):
    stream = stream or sys.stdout
    for name in sorted(PRESETS):
        stream.write(swatch_line(name, PRESETS[name]) + "\n")


if __name__ == "__main__":
    dump()
