# daemon-tool
"""Anglican, Lutheran and Armenian observances on Gregorian civil dates."""
from collections import defaultdict
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from crossfetch_calendar import easter


LABELS = {
    "ap": "Anglican · Church of England",
    "af": "Anglican · Church of England",
    "an": "Anglican · Church of England (calendar date)",
    "aw": "Anglican · Church of England",
    "lf": "Lutheran · LCMS",
    "lc": "Lutheran · LCMS (commemoration)",
    "ar": "Armenian Apostolic · Gregorian calendar",
}
DAY = timedelta(days=1)


def sunday_on_or_after(day):
    return day + (6 - day.weekday()) * DAY


@lru_cache(maxsize=4)
def catalogue(assets):
    rows = []
    for name in ("anglican", "lutheran", "armenian", "seasons"):
        path = assets / "calendar" / f"other-{name}.tsv"
        for line in path.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                rows.append(tuple(line.split("\t")))
    return rows


def dates(rule, year, anchors):
    if rule[0].isalpha():
        yield anchors[rule[0]] + int(rule[1:]) * DAY
        return
    start, _, end = rule.partition("..")
    month, day = map(int, start.split("-"))
    for number in range(day, int(end or day) + 1):
        yield date(year, month, number)


def english_transfers(year, pascha, advent, rows):
    """Allocate English Festivals to the next available permitted weekday."""
    palm = pascha - 7 * DAY
    octave = pascha + 7 * DAY
    principal = {pascha - n * DAY for n in (0, 1, 2, 3)} | {
        pascha + n * DAY for n in (39, 49, 56)}
    reserved = set(principal)
    festivals = {}
    for grade, rule, _, _ in rows:
        if grade in ("af", "ap"):
            month, day = map(int, rule.split("-"))
            nominal = date(year, month, day)
            festivals[nominal] = (grade, rule)
            reserved.add(nominal)
    pending = []
    transfers = {}
    # A Festival's original date is released when transfer is compulsory.
    for day, (grade, rule) in festivals.items():
        window = palm <= day <= octave and rule in {"03-19", "03-25", "04-23", "04-25"}
        lenten_sunday = pascha - 46 * DAY <= day <= pascha + 49 * DAY
        advent_sunday = advent <= day < date(year, 12, 25)
        mandatory = day.weekday() == 6 and (
            rule == "03-25" or grade == "af" and (lenten_sunday or advent_sunday))
        if window or mandatory or (grade == "af" and day in principal):
            reserved.discard(day)
            # The Annunciation precedes Joseph. George precedes Mark.
            priority = 0 if rule in ("03-25", "04-23") else 1
            pending.append((octave + DAY if window else day + DAY, priority, day))
    reserved.update(principal)
    for target, _, day in sorted(pending):
        while target in reserved or target.weekday() == 6:
            target += DAY
        transfers[day] = target
        reserved.add(target)
    return transfers


@lru_cache(maxsize=12)
def year_calendar(year, assets):
    pascha = easter(year)
    advent = sunday_on_or_after(date(year, 11, 27))
    anchors = {
        "E": pascha, "D": advent,
        "M": sunday_on_or_after(date(year, 8, 12)),   # nearest August 15
        "X": sunday_on_or_after(date(year, 9, 11)),   # nearest September 14
        "B": sunday_on_or_after(date(year, 1, 7)),    # Baptism after January 6
        "S": sunday_on_or_after(date(year, 9, 1)),    # Creation in Christ
    }
    rows = catalogue(assets)
    transfers = english_transfers(year, pascha, advent, rows)
    entries = defaultdict(list)
    for grade, rule, art, name in rows:
        for day in dates(rule, year, anchors):
            observed = transfers.get(day, day) if grade in ("af", "ap") else day
            # Put major and seasonal observances before nominal saints on that date.
            priority = 1 if grade in ("an", "lc") else 0
            entries[observed].append((priority, name, LABELS[grade], art))
    return {day: [entry[1:] for entry in sorted(items, key=lambda entry: entry[0])]
            for day, items in entries.items()}


def other_observances(day, assets_dir):
    return year_calendar(day.year, Path(assets_dir)).get(day, ())
