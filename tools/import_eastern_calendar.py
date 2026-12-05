"""Regenerate the offline church calendar from two pinned upstream checkouts."""
import argparse
import gzip
import html
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

ORTHOCAL_REV = "63f5aa7acaff1422bbb40c0e0a1b29aca05bbb0e"
COPTIC_REV = "041a1752c086e4e1830ad0b0d11d3adaa25688ff"
MONTHS = "Tout Baba Hator Kiahk Toba Amshir Baramhat Baramouda Bashans Paona Epep Mesra Nasie".split()
FLOATS = {1001, 1002, 1003, 1004, 1010, 1031, 1039}
MOVABLE_TITLES = {-77, -63, *range(-8, 7)}


def source_json(checkout, revision, path):
    # Read the pinned Git object even if the working tree has local edits.
    data = subprocess.check_output(["git", "-C", str(checkout), "show", f"{revision}:{path}"])
    return json.loads(data)


def build(orthocal, synaxarium):
    days = source_json(orthocal, ORTHOCAL_REV, "fixtures/calendarium.json")
    days = {row["pk"]: row["fields"] for row in days if row["model"] == "calendarium.day"}
    commemorations = source_json(orthocal, ORTHOCAL_REV, "fixtures/commemorations.json")
    tables = {name: defaultdict(dict) for name in ("fixed", "civil", "pascha", "weekday", "coptic")}

    def add(table, key, title, tradition, priority):
        title = " ".join(html.unescape(title).split()).strip().rstrip(".")
        title = re.sub(r"^\d+\.\s*", "", title)
        if not title:
            return
        rows = tables[table][key]
        record = (title, tradition)
        rows[record] = min(priority, rows.get(record, priority))

    def location(day, civil=False):
        if day["month"]:
            key = f"{day['month']:02d}-{day['day']:02d}"
            return ("civil" if civil else "fixed"), key
        if day["pdist"] in FLOATS:
            return "weekday", str(day["pdist"])
        if -77 <= day["pdist"] <= 70:
            return "pascha", str(day["pdist"])
        return None

    for day in days.values():
        target = location(day)
        if not target:
            continue
        distance = day["pdist"]
        name = day["feast_name"]
        if distance == 0:
            name = "Holy Pascha (Resurrection of Christ)"
        elif distance in MOVABLE_TITLES:
            name = name or day["title"]
        if not name:
            continue
        priority = 14 - (day["feast_level"] or 0)
        if distance in (0, -7, -2, 39, 49) or (day["month"], day["day"]) in {(12, 25), (1, 6)}:
            priority = 0
        add(*target, name, day["tradition"], priority)

    for row in commemorations:
        if row["model"] != "commemorations.daycommemoration":
            continue
        fields = row["fields"]
        target = location(days[fields["day"]], fields["new_style"])
        if target:
            add(*target, fields["title"], fields["tradition"], 26 - (fields["rank"] or 0))

    coptic = source_json(synaxarium, COPTIC_REV, "synaxarium_coptic.json")
    for date_name, entry in coptic.items():
        day, month = date_name.split()
        key = f"{MONTHS.index(month) + 1:02d}-{int(day):02d}"
        for index, title in enumerate(entry["feasts"]):
            priority = 20 + index
            if index == 0 and key in {"04-29", "05-11"}:
                priority = 0
            elif index == 0 and key in {"01-01", "01-17", "05-06", "05-13", "06-08", "07-29",
                                         "09-24", "12-13", "12-16"}:
                priority = 7
            add("coptic", key, title, "coptic", priority)

    return {
        table: {
            key: sorted([priority, name, tradition] for (name, tradition), priority in rows.items())
            for key, rows in sorted(dates.items())
        }
        for table, dates in tables.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("orthocal", type=Path)
    parser.add_argument("coptic", type=Path)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[1] / "assets/calendar/eastern.json.gz")
    args = parser.parse_args()
    content = json.dumps(build(args.orthocal, args.coptic), ensure_ascii=False, separators=(",", ":"))
    # GzipFile sets the OS byte consistently across Python and zlib versions.
    with args.output.open("wb") as output, gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0) as archive:
        archive.write(content.encode("utf-8"))


if __name__ == "__main__":
    main()
