#!/usr/bin/env python3
"""Install Crossfetch for the current user."""
import argparse
import os
import shutil
import tempfile
from pathlib import Path


def install(source, destination, mode):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as tmp:
        name = Path(tmp.name)
    try:
        shutil.copyfile(source, name)
        name.chmod(mode)
        os.replace(name, destination)
    finally:
        if name.exists():
            name.unlink()


def main():
    windows = os.name == "nt"
    default_bin = (Path(os.environ["LOCALAPPDATA"]) / "Crossfetch" / "bin"
                   if windows else Path.home() / ".local" / "bin")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin-dir", type=Path, default=default_bin)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    cfg = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    cli = args.bin_dir / ("crossfetch.py" if windows else "crossfetch")
    for asset in sorted((root / "assets").rglob("*")):
        if asset.is_file():
            install(asset, cfg / "crossfetch" / asset.relative_to(root), 0o644)
    for module in sorted((root / "bin").glob("crossfetch_*.py")):
        install(module, args.bin_dir / module.name, 0o644)
    install(root / "bin/crossfetch", cli, 0o755)
    if windows:
        install(root / "bin/crossfetch.cmd", args.bin_dir / "crossfetch.cmd", 0o755)
    print(f"Installed {cli}")
    if str(args.bin_dir.resolve()) not in os.environ.get("PATH", "").split(os.pathsep):
        print(f"Add {args.bin_dir.resolve()} to PATH to run crossfetch by name.")


if __name__ == "__main__":
    main()
