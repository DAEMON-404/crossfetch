import os
import sys

# Tests import the repo's own copies in bin/, so the suite passes on any
# fresh checkout (CI included) — not only on a machine where crossfetch is
# installed into ~/.local/bin.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "bin")))
