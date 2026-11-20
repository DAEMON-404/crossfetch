import gzip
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
            self.assertIn(b"crossfetch@eclipse", output)
            self.assertNotIn(b"\x1b", output)
            self.assertIn(b"disk", output)
            if os.name == "nt":
                version = subprocess.check_output(["cmd", "/d", "/c", str(target / "crossfetch.cmd"), "--version"], env=env)
                self.assertIn(b"crossfetch 3.", version)

    def test_reject_negative_loops(self):
        self.assertEqual(subprocess.run([sys.executable, CLI, "--loops", "-1"],
                                        capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
