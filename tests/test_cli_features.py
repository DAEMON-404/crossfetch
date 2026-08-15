"""The hyfetch-inspired feature layer: presets on the logo, color modes,
alignment, custom masks, config round-trip — in-process where the seam is a
function, subprocess where the seam is the CLI."""
import json
import os
import re
import subprocess
import sys

import presets
from conftest import BIN, load_crossfetch

CF = os.path.join(BIN, "crossfetch")


def _run(*args, env_extra=None, home=None):
    env = {"PATH": os.environ.get("PATH", ""), "TERM": "xterm-256color",
           "COLORTERM": "truecolor"}
    if home:
        env["HOME"] = str(home)      # keeps the user's real config.json out
    if env_extra:
        env.update(env_extra)
    env = {k: v for k, v in env.items() if v is not None}   # None = unset
    return subprocess.run([sys.executable, CF, *args],
                          capture_output=True, text=True, env=env, timeout=30)


# ── in-process seams ────────────────────────────────────────────────────────
def test_config_round_trip(tmp_path):
    cf = load_crossfetch()
    path = str(tmp_path / "config.json")
    cf.save_config({"preset": "advent", "bands": True, "lightness": None,
                    "junk": "dropped"}, path)
    data = cf.load_config(path)
    assert data == {"preset": "advent", "bands": True}   # None + junk dropped


def test_load_config_survives_corruption(tmp_path):
    cf = load_crossfetch()
    path = tmp_path / "config.json"
    path.write_text("{not json")
    assert cf.load_config(str(path)) == {}
    path.write_text('["a list, not a dict"]')
    assert cf.load_config(str(path)) == {}
    assert cf.load_config(str(tmp_path / "missing.json")) == {}


def test_align_changes_gradient_direction():
    cf = load_crossfetch()
    cf.set_symbol("chi")
    old = cf.ALIGN
    try:
        cf.ALIGN = "horizontal"      # same row -> same t, regardless of column
        assert cf.cell_t(3, 1) == cf.cell_t(3, 9)
        assert cf.cell_t(0, 0) == 0.0 and cf.cell_t(cf.CH - 1, 0) == 1.0
        cf.ALIGN = "vertical"        # same column -> same t
        assert cf.cell_t(1, 4) == cf.cell_t(9, 4)
        cf.ALIGN = "diagonal"        # the poster drift: columns DO matter
        assert cf.cell_t(3, 1) != cf.cell_t(3, 9)
    finally:
        cf.ALIGN = old


def test_banded_preset_colors_the_cells_in_stripes():
    cf = load_crossfetch()
    cf.set_symbol("chi")
    old_p, old_b, old_a = cf.ACTIVE_PRESET, cf.BANDS, cf.ALIGN
    try:
        cf.ACTIVE_PRESET = [(10, 0, 0), (0, 10, 0)]
        cf.BANDS = True
        cf.ALIGN = "horizontal"
        top = cf.cell_color(0, cf.CW // 2)
        bottom = cf.cell_color(cf.CH - 1, cf.CW // 2)
        # checker() may fade toward the overlay, but the stripe hue survives:
        # the top cell is the red stripe, the bottom the green one.
        assert top[0] > top[1] and bottom[1] > bottom[0]
    finally:
        cf.ACTIVE_PRESET, cf.BANDS, cf.ALIGN = old_p, old_b, old_a


def test_preset_overrides_season_stops():
    cf = load_crossfetch()
    old_preset, old_stops = cf.ACTIVE_PRESET, cf.STOPS
    try:
        cf.ACTIVE_PRESET = [(1, 2, 3), (4, 5, 6)]
        cf.use_season_stops()
        assert cf.STOPS == [(1, 2, 3), (4, 5, 6)]
    finally:
        cf.ACTIVE_PRESET, cf.STOPS = old_preset, old_stops


def test_color_mode_switches_escapes():
    cf = load_crossfetch()
    try:
        cf.set_color_mode("8bit")
        assert cf.fg((255, 0, 0)) == "\033[38;5;196m"
        assert cf.bg_code((255, 0, 0)).startswith("\033[48;5;")
    finally:
        cf.set_color_mode("rgb")
    assert cf.fg((255, 0, 0)) == "\033[38;2;255;0;0m"


def test_set_custom_mask_block_and_art(tmp_path):
    cf = load_crossfetch()
    block = tmp_path / "block.txt"
    block.write_text("  ##  \n #### \n######\n")
    cf.set_custom_mask(str(block))
    assert not cf.IS_ART and cf.CH == 3 and cf.SW == cf.CW * cf.PX

    art = tmp_path / "art.txt"
    art.write_text("▟█▙\n▜█▛\n")
    cf.set_custom_mask(str(art))
    assert cf.IS_ART and cf.SW == cf.CW

    empty = tmp_path / "empty.txt"
    empty.write_text("   \n\n")
    try:
        cf.set_custom_mask(str(empty))
        assert False, "empty mask must raise"
    except ValueError:
        pass
    cf.set_symbol("chi")             # leave the module clean for other tests


# ── the CLI itself ──────────────────────────────────────────────────────────
def test_version_flag(tmp_path):
    r = _run("--version", home=tmp_path)
    assert r.returncode == 0 and r.stdout.startswith("crossfetch ")


def test_list_presets_shows_the_table(tmp_path):
    r = _run("--list", "presets", home=tmp_path)
    assert r.returncode == 0
    for name in ("advent", "pentecost", "marian"):
        assert name in r.stdout


def test_logo_with_preset_emits_truecolor(tmp_path):
    r = _run("--logo", "--preset", "advent", home=tmp_path)
    assert r.returncode == 0 and "\033[38;2;" in r.stdout


def test_logo_8bit_mode_never_emits_truecolor(tmp_path):
    r = _run("--logo", "--preset", "advent", "--color-mode", "8bit",
             home=tmp_path)
    assert r.returncode == 0
    assert "\033[38;5;" in r.stdout and "\033[38;2;" not in r.stdout


def test_unknown_preset_fails_helpfully(tmp_path):
    r = _run("--logo", "--preset", "nope", home=tmp_path)
    assert r.returncode == 2 and "advent" in r.stderr


def test_config_file_feeds_the_logo(tmp_path):
    cfgdir = tmp_path / ".config" / "crossfetch"
    cfgdir.mkdir(parents=True)
    (cfgdir / "config.json").write_text(json.dumps(
        {"preset": "#0a0b0c,#0d0e0f", "color_mode": "rgb"}))
    r = _run("--logo", home=tmp_path)
    assert r.returncode == 0
    assert "\033[38;2;10;11;12m" in r.stdout       # first preset color, top

    # ...and a CLI preset still outranks the saved one.
    r = _run("--logo", "--preset", "#010203,#040506", "--align", "horizontal",
             home=tmp_path)
    assert "\033[38;2;1;2;3m" in r.stdout
    assert "\033[38;2;10;11;12m" not in r.stdout


def test_env_twin_matches_flag(tmp_path):
    flag = _run("--logo", "--preset", "ichthys", home=tmp_path)
    env = _run("--logo", env_extra={"CROSS_PRESET": "ichthys"}, home=tmp_path)
    assert flag.stdout == env.stdout


def test_auto_mode_keeps_truecolor_without_colorterm(tmp_path):
    # v2.0 always emitted truecolor. A bare TERM=xterm-256color with no
    # COLORTERM (Apple Terminal, ssh without forwarding) must still get it —
    # auto only downgrades terminals that affirmatively cannot pass RGB.
    r = _run("--logo", env_extra={"COLORTERM": None}, home=tmp_path)
    assert "\033[38;2;" in r.stdout and "\033[38;5;" not in r.stdout


def test_auto_mode_downgrades_linux_console_and_screen(tmp_path):
    for env in ({"TERM": "linux", "COLORTERM": None},
                {"TERM": "screen-256color", "COLORTERM": None}):
        r = _run("--logo", env_extra=env, home=tmp_path)
        assert "\033[38;5;" in r.stdout and "\033[38;2;" not in r.stdout, env


def _distinct_fg_codes(out):
    return len(set(re.findall(r"\033\[38;2;[0-9;]+m", out)))


def test_cross_bands_off_beats_config_bands_true(tmp_path):
    cfgdir = tmp_path / ".config" / "crossfetch"
    cfgdir.mkdir(parents=True)
    (cfgdir / "config.json").write_text(json.dumps(
        {"preset": "#200000,#002000", "bands": True, "align": "horizontal"}))
    banded = _run("--logo", home=tmp_path)
    smooth = _run("--logo", env_extra={"CROSS_BANDS": "off"}, home=tmp_path)
    # Two stripes x the checker's two shades vs a per-row gradient.
    assert _distinct_fg_codes(banded.stdout) <= 6
    assert _distinct_fg_codes(smooth.stdout) > 8
