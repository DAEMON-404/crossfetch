"""silk — the opening animation (bloom / cross / silk / marble / ridge / loom).

Everything here drives the scene classes directly, so the suite never needs a
tty: a scene's frame() returns the escape string that would be written, and
the Grid keeps the cell glyphs + styles the string encodes."""
import os
import random
import re
import sys
import types

import pytest

BIN = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "bin"))

np = pytest.importorskip("numpy", reason="bloom/cross/marble need numpy") \
    if os.environ.get("SILK_TEST_REQUIRE_NUMPY") else None


def load_silk():
    if "silk" in sys.modules:
        return sys.modules["silk"]
    mod = types.ModuleType("silk")
    sys.modules["silk"] = mod
    with open(os.path.join(BIN, "silk"), encoding="utf-8") as f:
        code = f.read()
    if code.startswith("#!"):
        code = "\n" + code.split("\n", 1)[1]
    exec(code, mod.__dict__)
    return mod


SGR = re.compile(r"\x1b\[[0-9;]*m")
CUP = re.compile(r"\x1b\[\d+;\d+H")


def test_modes_registered():
    silk = load_silk()
    assert list(silk.SCENES) == ["bloom", "cross", "silk", "marble", "ridge", "loom"]
    assert silk.CYCLE[0] == "bloom"
    assert set(silk.NEEDS_NUMPY) == {"bloom", "cross", "marble"}
    assert "bloom" in silk.__doc__ and "cross" in silk.__doc__


def test_octant_table_complete():
    silk = load_silk()
    assert len(silk.OCTANT) == 256
    assert silk.OCTANT[0] == " " and silk.OCTANT[255] == "█"
    assert silk.OCTANT[0b00001111] == "▀" and silk.OCTANT[0b01010101] == "▌"
    # every glyph is a single code point (never a combining sequence)
    assert all(len(ch) == 1 for ch in silk.OCTANT)


def test_cycle_state_roundtrip(tmp_path, monkeypatch):
    silk = load_silk()
    monkeypatch.setattr(silk, "STATE", str(tmp_path / "mode"))
    seen = [silk.next_in_cycle() for _ in range(len(silk.CYCLE) + 1)]
    assert seen[0] == silk.CYCLE[0]
    assert seen[-1] == seen[0]              # wraps around


def _frame_glyphs(scene, out):
    """Every glyph the frame put on screen, from the Grid (or the raw string
    for the braille scenes that write directly)."""
    grid = getattr(scene, "grid", None)
    if grid is not None:
        return [c[0] for c in grid.prev if c is not None]
    return [ch for ch in SGR.sub("", CUP.sub("", out)) if ch.strip()]


@pytest.mark.parametrize("mode", ["silk", "ridge", "loom"])
def test_braille_scenes_draw(mode):
    silk = load_silk()
    scene = silk.make_scene(mode, 80, 24, random.Random(7), 1.0, 1.0)
    out = ""
    t = 0.0
    for _ in range(40):
        out = scene.frame(t, 1 / 60, min(1.0, t)) or out
        t += 1 / 60
    glyphs = _frame_glyphs(scene, out)
    assert glyphs, "%s drew nothing in 40 frames" % mode
    assert all(0x2800 <= ord(g) <= 0x28FF for g in glyphs)


@pytest.mark.parametrize("mode", ["bloom", "cross", "marble"])
def test_solid_scenes_draw(mode):
    pytest.importorskip("numpy")
    silk = load_silk()
    scene = silk.make_scene(mode, 100, 30, random.Random(7), 1.0, 1.0)
    assert type(scene).__name__.lower() == mode
    t = 0.0
    for _ in range(90):                      # 1.5 s: past the fade-in
        scene.frame(t, 1 / 60, min(1.0, t))
        t += 1 / 60
    cells = [c for c in scene.grid.prev if c is not None]
    assert len(cells) > 50, "%s barely drew (%d cells)" % (mode, len(cells))
    glyphs = {c[0] for c in cells}
    assert glyphs <= set(silk.OCTANT)
    styles = [c[1] for c in cells]
    assert all(s.startswith("\x1b[") for s in styles)
    if mode != "marble":
        # the 3D pieces: two-tone cells exist (fg+bg) and one-tone cells
        # explicitly drop the background so nothing bleeds across a run
        assert any("[48;2;" in s for s in styles)
        assert all("[48;2;" in s or "\x1b[49m" in s for s in styles)


def test_solid_frames_fade_out_cleanly():
    pytest.importorskip("numpy")
    silk = load_silk()
    scene = silk.make_scene("bloom", 60, 20, random.Random(3), 1.0, 1.0)
    scene.frame(3.0, 1 / 60, 1.0)
    assert any(c is not None for c in scene.grid.prev)
    scene.frame(3.02, 1 / 60, 0.0)           # gain 0 = everything cleared
    assert all(c is None for c in scene.grid.prev)


def test_flush_resets_style_before_blank():
    """A cell that goes dark must be drawn with the style reset, or the
    terminal paints the previous cell's background into the blank."""
    silk = load_silk()
    g = silk.Grid(3, 1)
    g.prev[2] = ("█", "x")                   # cell 2 was lit last frame
    g.cells[0] = ("█", "\x1b[38;2;1;2;3m\x1b[48;2;9;9;9m")
    out = g.flush()                          # cell 0 painted, cell 2 blanked
    assert out == "\x1b[1;1H\x1b[38;2;1;2;3m\x1b[48;2;9;9;9m█" + "\x1b[1;3H" + silk.RESET + " "


def test_silk_is_a_noop_without_a_tty(monkeypatch):
    silk = load_silk()
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    assert silk.run("bloom", 0.1) is False
