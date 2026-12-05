from datetime import date
import gzip
import io
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "bin/crossfetch"
sys.path.insert(0, str(CLI.parent))
loader = importlib.machinery.SourceFileLoader("crossfetch", str(CLI))
cf = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(cf)


class EclipseTests(unittest.TestCase):
    def test_frames(self):
        art = cf.frames()
        self.assertEqual(len(art), 30)
        self.assertNotEqual(art[0], art[15])
        for frame in art:
            self.assertEqual(len(frame), 19)
            self.assertTrue(all(len(re.sub(r"\x1b\[[0-9;]*m", "", line)) == 37 for line in frame))
        still = subprocess.check_output([sys.executable, ROOT / "tools/eclipse.py"])
        self.assertEqual(still.decode().splitlines(), art[0])

    def test_narrow_panel(self):
        stats = {"title": ("wide", "system"), "chip": "界" * 80, "disk": (400, 1000)}
        for width in (5, 16, 39, 80):
            for line in cf.panel(stats, width, False, False):
                self.assertLessEqual(sum(cf.cell_width(c) for c in line), width)

    def test_private_collection(self):
        with mock.patch.object(cf, "local_ip", side_effect=AssertionError):
            stats = cf.collect(True)
        self.assertNotIn("ip", stats)
        self.assertEqual(stats["title"], ("crossfetch", "eclipse"))
        self.assertGreater(stats["disk"][1], 0)
        self.assertTrue(stats["os"])

    def test_install_and_pipe(self):
        with tempfile.TemporaryDirectory(prefix="eclipse install ") as tmp:
            target = Path(tmp) / "bin"
            cfg = Path(tmp) / "custom config"
            env = dict(os.environ, XDG_CONFIG_HOME=str(cfg), PYTHONUTF8="1")
            for _ in range(2):
                subprocess.run([sys.executable, ROOT / "install.py", "--bin-dir", target], env=env, check=True)
            cli = target / ("crossfetch.py" if os.name == "nt" else "crossfetch")
            self.assertEqual(cli.read_bytes(), CLI.read_bytes())
            self.assertEqual(gzip.decompress((cfg / "crossfetch/assets/eclipse.gz").read_bytes()),
                             gzip.decompress(cf.asset_path().read_bytes()))
            output = subprocess.check_output([sys.executable, cli, "--private"], env=env, cwd=tmp)
            self.assertIn(b"crossfetch@", output)
            self.assertNotIn(b"\x1b", output)
            self.assertIn(b"disk", output)
            if os.name == "nt":
                version = subprocess.check_output(["cmd", "/d", "/c", str(target / "crossfetch.cmd"), "--version"], env=env)
                self.assertIn(b"crossfetch 3.", version)

    def test_church_calendar(self):
        for name, stamp in {
            "epiphany": "2026-01-06", "ash-wednesday": "2026-02-18",
            "palm-sunday": "2026-03-29", "good-friday": "2026-04-03",
            "easter": "2026-04-05", "ascension": "2026-05-14",
            "pentecost": "2026-05-24", "all-saints": "2026-11-01",
            "christmas": "2026-12-25",
        }.items():
            self.assertEqual(cf.calendar_day(date.fromisoformat(stamp))[0], name)
        self.assertEqual(cf.calendar_day(date(2027, 3, 28))[0], "easter")
        for stamp, season in [("2026-11-28", ""), ("2026-11-29", "Advent"),
                              ("2026-12-26", "Christmastide"), ("2027-01-05", "Christmastide"),
                              ("2026-03-28", "Lent"), ("2026-04-04", "Holy Week"),
                              ("2026-05-23", "Eastertide"), ("2026-05-25", "")]:
            self.assertEqual(cf.calendar_day(date.fromisoformat(stamp))[1], season)
        self.assertNotEqual(cf.daily_verse(date(2026, 11, 20)), cf.daily_verse(date(2026, 11, 21)))

    def test_holiday_art(self):
        stills = set()
        for name in cf.FEASTS:
            frames = cf.frames(name)
            self.assertEqual(len(frames), 48, name)
            self.assertNotEqual(frames[0], frames[12], name)
            stills.add(tuple(frames[0]))
            for frame in frames:
                self.assertEqual(len(frame), 19)
                self.assertTrue(all(len(re.sub(r"\x1b\[[0-9;]*m", "", row)) == 37 for row in frame))
        self.assertEqual(len(stills), len(cf.FEASTS))
        self.assertEqual(cf.FEASTS["christmas"].accents, ("snow", "scarlet", "evergreen"))
        self.assertEqual(cf.FEASTS["easter"].accents, ("gold", "snow"))

    def test_holiday_verse_on_fresh_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "bin"
            env = dict(os.environ, XDG_CONFIG_HOME=str(Path(tmp) / "settings"))
            subprocess.run([sys.executable, ROOT / "install.py", "--bin-dir", dest], env=env, check=True)
            cli = dest / ("crossfetch.py" if os.name == "nt" else "crossfetch")
            output = subprocess.check_output([sys.executable, cli, "--holiday", "easter", "--verse"],
                                             cwd=tmp, env=env).decode("utf-8")
            self.assertIn("Matthew 28:6", output)
            self.assertIn("Easter", output)
            self.assertNotIn("\x1b", output)
            installed = Path(env["XDG_CONFIG_HOME"]) / "crossfetch/assets"
            for name in cf.FEASTS:
                path = Path("holidays") / (name + ".gz")
                self.assertEqual((installed / path).read_bytes(), (ROOT / "assets" / path).read_bytes())

    @unittest.skipIf(os.name == "nt", "mock POSIX terminal")
    def test_first_showing_and_replay(self):
        class Terminal(io.StringIO):
            def isatty(self):
                return True

        def launch(*args, cols=100):
            screen = Terminal()
            with mock.patch.object(sys, "argv", ["crossfetch", *args]), \
                 mock.patch.object(sys, "stdout", screen), mock.patch.object(sys, "stdin", Terminal()), \
                 mock.patch.object(cf.shutil, "get_terminal_size", return_value=os.terminal_size((cols, 28))), \
                 mock.patch.object(cf, "play") as play:
                cf.main()
            self.assertIn("Luke 2:11", screen.getvalue())
            return play.call_count

        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.dict(os.environ, {"TERM": "xterm", "XDG_STATE_HOME": tmp}, clear=True), \
             mock.patch.object(cf, "date") as clock, \
             mock.patch.object(cf, "collect", return_value={"title": ("test", "home")}):
            clock.today.return_value = date(2026, 12, 25)
            self.assertEqual(launch("--static"), 0)
            self.assertEqual(launch("--verse", cols=42), 0)
            self.assertEqual(launch("--holiday", "christmas"), 1)
            self.assertEqual(launch(cols=80), 1)
            self.assertEqual(launch(), 0)
            self.assertEqual(launch("--holiday", "christmas"), 1)
            clock.today.return_value = date(2027, 12, 25)
            self.assertEqual(launch(), 1)

    def test_reject_negative_loops(self):
        self.assertEqual(subprocess.run([sys.executable, CLI, "--loops", "-1"],
                                        capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
