# daemon-tool
"""Eastern Orthodox and Oriental Orthodox observances on a Gregorian civil day."""
import gzip
import json
from datetime import date
from functools import lru_cache
from pathlib import Path

ORDINAL_EPOCH = 1721425  # Add to Python's Gregorian ordinal to get the integer JDN.
COPTIC_EPOCH = 1825030   # 1 Tout AM 1, 29 August AD 284 Julian.
# Key these overrides by title. Other saints often share a patron's date.
NAMED_ART = {
    "Nativity of Christ": "christmas",
    "Theophany of Our Lord and Savior Jesus Christ": "epiphany",
    "Holy Greatmartyr, Victorybearer and Wonderworker George": "st-george",
    "Holy Apostle Andrew the First Called": "st-andrew",
    "The Feast of the Nativity of Our Lord Jesus Christ (Christmas)": "christmas",
    "The Holy Theophany of Our Lord, God and Savior, Jesus Christ (Baptism of the Lord christ)": "epiphany",
}
REGIONS = {"common": "", "slavic": " · Slavic", "greek": " · Greek"}
PASCHAL_ART = {-7: "palm-sunday", -2: "good-friday", 0: "easter", 39: "ascension",
               49: "pentecost", 56: "all-saints", 63: "all-saints"}
COPTIC_MOVABLE = {
    -69: ("Beginning of the Fast of Nineveh (Jonah's Fast)", "feast"),
    -66: ("Feast of Nineveh (Jonah's Passover)", "feast"),
    -55: ("Beginning of the Great Lent", "feast"),
    -8: ("Lazarus Saturday", "feast"),
    -7: ("Palm Sunday", "palm-sunday"),
    -3: ("Covenant Thursday", "feast"),
    -2: ("Great Friday", "good-friday"),
    -1: ("Bright Saturday", "feast"),
    0: ("Glorious Feast of the Resurrection", "easter"),
    7: ("Thomas Sunday", "apostle"),
    39: ("Feast of the Ascension", "ascension"),
    49: ("Feast of Pentecost", "pentecost"),
    50: ("Beginning of the Apostles’ Fast", "apostle"),
}
# A seven-day window and a weekday uniquely identify each of these local feasts.
WEEKDAY_FEASTS = (
    (1001, 7, 13, 19, 6), (1002, 10, 11, 17, 6), (1003, 10, 19, 25, 5),
    (1004, 11, 2, 8, 6), (1010, 12, 11, 17, 6), (1031, 1, 22, 28, 6),
    (1039, 11, 1, 7, 5),
)


@lru_cache(maxsize=2)
def _tables(assets_dir):
    with gzip.open(Path(assets_dir) / "calendar" / "eastern.json.gz", "rt", encoding="utf-8") as data:
        tables = json.load(data)
    with (Path(assets_dir) / "calendar" / "eastern-tewahedo.json").open(encoding="utf-8") as data:
        tables["tewahedo"] = json.load(data)
    return tables


def _julian_jdn(year, month, day):
    march_shift = (14 - month) // 12
    year += 4800 - march_shift
    month += 12 * march_shift - 3
    return day + (153 * month + 2) // 5 + 365 * year + year // 4 - 32083


def _julian_date(jdn):
    days = jdn + 32082
    year = (4 * days + 3) // 1461
    day_of_year = days - 1461 * year // 4
    month = (5 * day_of_year + 2) // 153
    return year - 4800 + month // 10, month + 3 - 12 * (month // 10), day_of_year - (153 * month + 2) // 5 + 1


def _coptic_date(jdn):
    cycle, remaining = divmod(jdn - COPTIC_EPOCH, 1461)
    year = 4 * cycle + 1
    for length in (365, 365, 366):
        if remaining < length:
            break
        year += 1
        remaining -= length
    month, day = divmod(remaining, 30)
    return year, month + 1, day + 1


@lru_cache(maxsize=16)
def _pascha_jdn(year):
    moon = (19 * (year % 19) + 15) % 30
    weekday = (2 * (year % 4) + 4 * (year % 7) - moon + 34) % 7
    month, day = divmod(moon + weekday + 114, 31)
    return _julian_jdn(year, month, day + 1)


def _art(name, fallback):
    lower = name.casefold()
    if any(t in lower for t in ("thanksgiving to god", "fast of ", "fasting of ", "beginning of the pentecostarion")):
        return "feast"
    if "theotokos" in lower or "virgin mary" in lower or "virgin st. mary" in lower:
        return "marian"
    if "martyr" in lower:
        return "martyr"
    if "apostle" in lower or "evangelist" in lower:
        return "apostle"
    if any(t in lower for t in ("bishop", "patriarch", "pope ", "metropolitan", "hierarch", "abp.")):
        return "bishop"
    if any(t in lower for t in ("monk", "monastic", "abbot", "abbess", "hermit", "anchorite")):
        return "monastic"
    return fallback


def _key(month, day):
    return f"{month:02d}-{day:02d}"


def eastern_observances(day, assets_dir):
    tables = _tables(assets_dir)
    ranked = []
    jdn = day.toordinal() + ORDINAL_EPOCH
    _, old_month, old_day = _julian_date(jdn)
    pascha = _pascha_jdn(day.year)
    distance = jdn - pascha

    def include(table, key, calendar, art=None):
        for priority, name, region in tables[table].get(key, ()):
            label = ("Coptic Orthodox" if region == "coptic"
                     else "Eastern Orthodox" + REGIONS[region])
            fallback = "feast" if priority <= 15 else "saint"
            theme = NAMED_ART.get(name) or _art(name, fallback)
            if art and priority <= 15:
                theme = art
            if theme == "st-george" and "nominal date" in calendar:
                theme = "martyr"
            ranked.append((priority, name, f"{label} · {calendar}", theme))

    include("pascha", str(distance), "Paschal cycle", PASCHAL_ART.get(distance))
    current_fixed = ((day.month, day.day, "Gregorian fixed"), (old_month, old_day, "Julian fixed"))
    for month, number, calendar in current_fixed:
        key = _key(month, number)
        if key == "04-23" and calendar == "Gregorian fixed" and distance <= 0:
            include("fixed", key, "Gregorian fixed (nominal date)")
        else:
            include("fixed", key, calendar)
        if key in {"12-24", "01-05"}:
            name = "Eve of the Nativity of Christ" if month == 12 else "Eve of Theophany"
            ranked.append((7, name, f"Eastern Orthodox · {calendar}", "feast"))
        for index, rule_month, first, last, weekday in WEEKDAY_FEASTS:
            if month == rule_month and first <= number <= last and day.weekday() == weekday:
                include("weekday", str(index), calendar)

    include("civil", _key(day.month, day.day), "civil date")
    if distance == 1 and date(day.year, 4, 23) < day:
        ranked.append((5, "St George the Great Martyr (transferred to Bright Monday)",
                       "Eastern Orthodox · Greek · Gregorian fixed", "st-george"))

    coptic_year, month, number = _coptic_date(jdn)
    if coptic_year >= 1:
        coptic_key = _key(month, number)
        include("coptic", coptic_key, "Alexandrian calendar")
        if coptic_key == "04-28" and (old_month, old_day) == (12, 25):
            ranked.append((0, "Feast of the Nativity of Christ (28 Kiahk)",
                           "Coptic Orthodox · Alexandrian calendar", "christmas"))
        if distance in COPTIC_MOVABLE:
            name, theme = COPTIC_MOVABLE[distance]
            ranked.append((0 if distance in {-7, -2, 0, 39, 49} else 10,
                           name, "Coptic Orthodox · Paschal cycle", theme))

    # Ge’ez and Coptic calendars share month and day boundaries. Their feast lists differ.
    for tradition, rules in tables["tewahedo"].items():
        if coptic_year + 276 < 1:
            continue
        calendar = f"{tradition} · Ge’ez calendar"
        fixed = rules["fixed"].get(_key(month, number))
        monthly = rules["monthly"].get(str(number))
        movable = rules["pascha"].get(str(distance))
        if (old_month, old_day) == (12, 25):
            name, theme = rules["nativity"]
            ranked.append((0, name, calendar, theme))
        if fixed:
            name, theme = fixed
            ranked.append((0 if theme == "epiphany" else 7, name, calendar, theme))
        if monthly:
            name, theme = monthly
            ranked.append((24, name, calendar, theme))
        if movable:
            name, theme = movable
            ranked.append((0 if distance in {-7, -2, 0, 39, 49} else 10,
                           name, f"{tradition} · Paschal cycle", theme))

    # Stable sorting preserves the primary title ahead of other traditions' entries.
    return [(name, label, art) for _, name, label, art in sorted(ranked, key=lambda row: row[0])]
