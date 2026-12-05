"""Regenerate the offline Catholic calendar from pinned romcal packages."""

import argparse
import calendar
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
from crossfetch_calendar import easter

VERSION = "3.0.0-dev.144"
REVISION = "2e14abacce219ff08df84f550f967db9743fe6c9"
UPSTREAM = f"https://raw.githubusercontent.com/romcal/romcal/{REVISION}"


def representative_years():
    years = {}
    for year in sorted(range(1583, 9999), key=lambda y: abs(2026 - y)):
        signature = f"{int(calendar.isleap(year))}-{easter(year):%m-%d}"
        years.setdefault(signature, year)
        if len(years) == 70:
            return dict(sorted(years.items()))
    raise RuntimeError("Could not cover all Gregorian Easter dates")


def archive_json(archive, name, obj):
    info = zipfile.ZipInfo(name)
    info.create_system = 3
    info.external_attr = 0o644 << 16
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
    archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build(args, temp):
    input_doc = "docs/calendar-plugins.md"
    if args.romcal_source:
        manifest_text = (args.romcal_source / input_doc).read_text()
    else:
        with urlopen(f"{UPSTREAM}/{input_doc}") as response:
            manifest_text = response.read().decode()
    editions = re.findall(
        r"\|\s*([^|\n]+?)\s*\|\s*`(@romcal/calendar\.[^@]+)@dev`\s*\|", manifest_text
    )
    if len(editions) != 107:
        raise ValueError("Expected all 107 romcal calendar editions")
    manifest = temp / "editions.json"
    manifest.write_text(json.dumps(editions))
    modules = args.node_modules or (temp / "node_modules")
    if not args.node_modules:
        packages = ["romcal", *(pkg for _, pkg in editions)]
        subprocess.run(
            [
                "npm",
                "install",
                "--prefix",
                str(temp),
                "--ignore-scripts",
                "--no-audit",
                "--no-fund",
                *(f"{pkg}@{VERSION}" for pkg in packages),
            ],
            check=True,
        )
    for pkg in ["romcal", *(pkg for _, pkg in editions)]:
        if (
            json.loads((modules / pkg / "package.json").read_text())["version"]
            != VERSION
        ):
            raise ValueError(f"Expected {pkg}@{VERSION}")
    years = representative_years()
    batches = [list(years.values())[i :: args.jobs] for i in range(args.jobs)]

    def export(batch):
        subprocess.run(
            [
                "node",
                str(ROOT / "tools/western_export.cjs"),
                str(modules.resolve()),
                str(manifest),
                str(temp),
                *map(str, batch),
            ],
            check=True,
        )

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(export, batches))
    catalog = {}
    ids = set()
    output = temp / "western.zip"
    with zipfile.ZipFile(output, "w") as archive:
        for signature, year in years.items():
            daily = json.loads((temp / f"{year}.json").read_text())
            index = {}
            for day, entries in sorted(daily.items()):
                records = []
                for event_id, *row in entries:
                    ids.add(event_id)
                    records.append(catalog.setdefault(tuple(row), len(catalog)))
                index[day] = records
            archive_json(archive, signature + ".json", index)
        archive_json(archive, "catalog.json", list(catalog))
        archive_json(
            archive,
            "sources.json",
            {
                "romcal": VERSION,
                "revision": REVISION,
                "editions": editions,
                "observance_count": len(ids),
            },
        )
    dest = ROOT / "assets/calendar/western.zip"
    dest.write_bytes(output.read_bytes())
    print(
        f"{len(ids)} observances in {len(editions)} editions, {len(years)} layouts, {dest.stat().st_size:,} bytes"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--romcal-source",
        type=Path,
        help="Local checkout of the pinned romcal revision",
    )
    parser.add_argument(
        "--node-modules",
        type=Path,
        help="Directory with pinned romcal packages preinstalled",
    )
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=3)
    with tempfile.TemporaryDirectory(prefix="crossfetch-western-") as tempdir:
        build(parser.parse_args(), Path(tempdir))
