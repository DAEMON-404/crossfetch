import colorsys

import pytest

import presets


# ── the palette table ───────────────────────────────────────────────────────
def test_every_preset_has_at_least_two_valid_colors():
    assert len(presets.PRESETS) >= 10
    for name, colors in presets.PRESETS.items():
        assert len(colors) >= 2, name
        for c in colors:
            assert len(c) == 3 and all(0 <= v <= 255 for v in c), (name, c)


def test_preset_names_are_kebab_case():
    for name in presets.PRESETS:
        assert name == name.lower() and "_" not in name, name


# ── hex parsing ─────────────────────────────────────────────────────────────
def test_from_hex_long_short_and_bare():
    assert presets.from_hex("#8e1600") == (142, 22, 0)
    assert presets.from_hex("8e1600") == (142, 22, 0)
    assert presets.from_hex("#fff") == (255, 255, 255)


def test_from_hex_rejects_garbage():
    for bad in ("", "#12345", "#gggggg", "#12"):
        with pytest.raises(ValueError):
            presets.from_hex(bad)


def test_to_hex_round_trips():
    assert presets.from_hex(presets.to_hex((142, 22, 0))) == (142, 22, 0)


# ── resolution ──────────────────────────────────────────────────────────────
def test_resolve_by_name_and_underscore_alias():
    assert presets.resolve("advent") == presets.PRESETS["advent"]
    assert presets.resolve("HOLY_WEEK") == presets.PRESETS["holy-week"]


def test_resolve_literal_hex_list():
    assert presets.resolve("#8e1600,#f6a21d") == [(142, 22, 0), (246, 162, 29)]


def test_resolve_literal_needs_two_colors():
    with pytest.raises(ValueError):
        presets.resolve("#8e1600")


def test_resolve_random_is_a_known_preset():
    assert presets.resolve("random") in list(presets.PRESETS.values())


def test_resolve_unknown_names_the_choices():
    with pytest.raises(ValueError) as e:
        presets.resolve("nope")
    assert "advent" in str(e.value) and "random" in str(e.value)


# ── lightness math ──────────────────────────────────────────────────────────
def _hsl_l(rgb):
    return colorsys.rgb_to_hls(*[v / 255.0 for v in rgb])[1]


def test_set_lightness_pins_hsl_l():
    for target in (0.2, 0.5, 0.8):
        out = presets.set_lightness((142, 22, 0), target)
        assert abs(_hsl_l(out) - target) < 0.02


def test_lighten_redistributes_instead_of_clipping():
    # 2x on a saturated warm color must not clip to a hue-shifted yellow:
    # overflow spills into the other channels instead.
    out = presets.lighten((200, 120, 40), 2.0)
    assert all(0 <= v <= 255 for v in out)
    assert out[0] == 255                       # the driver channel saturates
    assert out[2] > 80                         # ...and the rest are lifted


def test_lighten_caps_at_white():
    assert presets.lighten((250, 250, 250), 10.0) == (255, 255, 255)


def test_adjust_set_l_wins_over_scale():
    colors = [(142, 22, 0), (246, 162, 29)]
    out = presets.adjust(colors, set_l=0.5, scale=3.0)
    assert all(abs(_hsl_l(c) - 0.5) < 0.02 for c in out)


def test_adjust_none_is_a_copy():
    colors = [(1, 2, 3)]
    out = presets.adjust(colors)
    assert out == colors and out is not colors


# ── painting ────────────────────────────────────────────────────────────────
def test_gradient_hits_both_ends():
    colors = [(0, 0, 0), (255, 255, 255)]
    assert presets.gradient(colors, 0.0) == (0, 0, 0)
    assert presets.gradient(colors, 1.0) == (255, 255, 255)
    mid = presets.gradient(colors, 0.5)
    assert all(100 < v < 155 for v in mid)


def test_banded_gives_equal_discrete_stripes():
    colors = [(10, 0, 0), (0, 10, 0), (0, 0, 10)]
    assert presets.banded(colors, 0.0) == (10, 0, 0)
    assert presets.banded(colors, 0.34) == (0, 10, 0)
    assert presets.banded(colors, 0.99) == (0, 0, 10)
    assert presets.banded(colors, 1.0) == (0, 0, 10)   # clamped, not wrapped


# ── terminal capability ─────────────────────────────────────────────────────
def _mode(monkeypatch, colorterm, term, term_program=None):
    monkeypatch.setenv("COLORTERM", colorterm) if colorterm is not None \
        else monkeypatch.delenv("COLORTERM", raising=False)
    monkeypatch.setenv("TERM", term)
    if term_program is None:
        monkeypatch.delenv("TERM_PROGRAM", raising=False)
    else:
        monkeypatch.setenv("TERM_PROGRAM", term_program)
    return presets.detect_color_mode()


def test_detect_color_mode_ladder(monkeypatch):
    assert _mode(monkeypatch, "truecolor", "xterm-256color") == "rgb"
    assert _mode(monkeypatch, "truecolor", "screen-256color") == "8bit"
    assert _mode(monkeypatch, "truecolor", "screen-256color", "tmux") == "rgb"
    assert _mode(monkeypatch, None, "xterm-kitty") == "rgb"
    assert _mode(monkeypatch, None, "linux") == "ansi"
    assert _mode(monkeypatch, None, "xterm-256color") == "8bit"
    assert _mode(monkeypatch, None, "dumb") == "rgb"   # optimistic default


def test_to_8bit_landmarks():
    assert presets.to_8bit((0, 0, 0)) == 16            # cube black
    assert presets.to_8bit((255, 255, 255)) == 231     # cube white
    assert presets.to_8bit((255, 0, 0)) == 196         # pure red corner
    gray = presets.to_8bit((128, 128, 128))
    assert 232 <= gray <= 255                          # mid-gray -> gray ramp


def test_fg_bg_escape_shapes():
    assert presets.fg((1, 2, 3)) == "\033[38;2;1;2;3m"
    assert presets.bg((1, 2, 3)) == "\033[48;2;1;2;3m"
    assert presets.fg((255, 0, 0), "8bit") == "\033[38;5;196m"
    assert presets.bg((255, 0, 0), "8bit").startswith("\033[48;5;")


def test_default_lightness_direction():
    assert presets.default_lightness("dark") > presets.default_lightness("light")
