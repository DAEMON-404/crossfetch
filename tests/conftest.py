import os
import sys
import types

# Tests import the repo's own copies in bin/, so the suite passes on any
# fresh checkout (CI included) — not only on a machine where crossfetch is
# installed into ~/.local/bin.
BIN = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "bin"))
sys.path.insert(0, BIN)


def load_crossfetch():
    """The bin/crossfetch script as an importable module (it has no .py
    extension, so a plain import cannot find it). Cached in sys.modules so
    every test file shares one copy of the module's globals."""
    if "crossfetch" in sys.modules:
        return sys.modules["crossfetch"]
    mod = types.ModuleType("crossfetch")
    sys.modules["crossfetch"] = mod
    with open(os.path.join(BIN, "crossfetch")) as f:
        code = f.read()
    if code.startswith("#!"):          # skip the shebang line
        code = "\n" + code.split("\n", 1)[1]
    exec(code, mod.__dict__)
    return mod
