# daemon-tool
"""Look up and select observances without conflating different church calendars."""

import re
import unicodedata
from datetime import date, timedelta
from typing import NamedTuple

from crossfetch_calendar import FEASTS, PATRONS, calendar_day

CALENDARS = (
    "all",
    "featured",
    "catholic",
    "orthodox",
    "coptic",
    "ethiopian",
    "eritrean",
    "armenian",
    "anglican",
    "lutheran",
)
PALETTES = {
    "saint": ("gold", "snow"),
    "martyr": ("scarlet", "gold"),
    "marian": ("saltire", "snow", "gold"),
    "apostle": ("gold", "foam"),
    "bishop": ("iris", "gold"),
    "monastic": ("evergreen", "gold"),
    "feast": ("snow", "gold"),
}


def slug(text):
    plain = (
        unicodedata.normalize("NFKD", text.casefold())
        .encode("ascii", "ignore")
        .decode()
    )
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


class Observance(NamedTuple):
    name: str
    source: str
    art: str

    @property
    def key(self):
        return slug(self.name)

    @property
    def accents(self):
        if self.art in FEASTS:
            return FEASTS[self.art].accents
        return PALETTES[self.art]


def featured(key):
    return Observance(FEASTS[key].name, "Featured calendar", key)


def day_entries(day, assets, calendar="all"):
    entries = []
    if calendar in ("all", "featured"):
        key = calendar_day(day)[0]
        if key:
            entries.append(featured(key))
        patron = PATRONS.get((day.month, day.day))
        if patron and patron != key:
            entries.append(featured(patron))
    if calendar in ("all", "catholic"):
        from crossfetch_western import western_observances

        entries.extend(Observance(*row) for row in western_observances(day, assets))
    if calendar in ("all", "orthodox", "coptic", "ethiopian", "eritrean"):
        from crossfetch_eastern import eastern_observances

        for row in eastern_observances(day, assets):
            tradition = row[1].split(" ", 1)[0].casefold()
            group = "orthodox" if tradition == "eastern" else tradition
            if calendar in ("all", group):
                entries.append(Observance(*row))
    if calendar in ("all", "armenian", "anglican", "lutheran"):
        from crossfetch_other import other_observances

        for row in other_observances(day, assets):
            if calendar == "all" or row[1].casefold().startswith(calendar):
                entries.append(Observance(*row))
    return list(dict.fromkeys(entries))


def principal_scene(entry):
    """Several secondary observances use their principal feast's artwork."""
    if entry.art not in FEASTS:
        return None
    title = entry.name.casefold()
    secondary = (
        "within the octave",
        "afterfeast",
        "forefeast",
        "leavetaking",
        "second palm sunday",
        "christmas eve",
        "eve of",
        "sunday after",
        "sunday before",
    )
    return None if any(term in title for term in secondary) else entry.art


def highlight(day, entries):
    """Give the day’s main feast precedence across overlapping calendars."""
    if not entries:
        return None
    scenes = [(entry, principal_scene(entry)) for entry in entries]
    for theme in ("easter", "good-friday"):
        for entry, scene in scenes:
            if scene == theme:
                return entry
    if entries[0].source == "Featured calendar":
        return entries[0]
    for entry, scene in scenes:
        if scene:
            return entry
    # Each tradition gets one candidate in its source's own precedence order.
    # Otherwise a calendar with thousands of entries would dominate the splash.
    candidates = {}
    for entry in entries:
        group = entry.source.split(" ", 1)[0]
        candidates.setdefault(group, entry)
    choices = list(candidates.values())
    return choices[day.toordinal() % len(choices)]


def year_days(year):
    day = date(year, 1, 1)
    for offset in range(date(year, 12, 31).toordinal() - day.toordinal() + 1):
        yield day + timedelta(days=offset)


def search_term(text):
    normalized = slug(text)
    return re.sub(r"\bsaints?\b|\bsts\b", "st", normalized)


FEAST_ALIASES = {
    "easter": "Easter Pascha Resurrection",
    "christmas": "Christmas Nativity",
    "epiphany": "Epiphany Theophany",
    "st-andrew": "St Andrew",
    "st-george": "St George",
}


def matches(entry, query):
    title = search_term(entry.name)
    if query in ("easter", "pascha"):
        in_title = query in title.split("-")
    else:
        in_title = query in title
    # Match complete words in labels so "Easter" doesn't match "Eastern".
    label = "-" + search_term(entry.source) + "-"
    aliases = search_term(
        FEAST_ALIASES.get(
            principal_scene(entry), entry.art if entry.art in FEASTS else ""
        )
    )
    return in_title or f"-{query}-" in label or f"-{query}-" in f"-{aliases}-"


def find_entries(year, query, assets, calendar):
    term = search_term(query)
    if not term:
        raise ValueError("enter a saint, feast or calendar name to search")
    for day in year_days(year):
        for entry in day_entries(day, assets, calendar):
            if matches(entry, term):
                yield day, entry


def featured_key(name):
    key = slug(name or "")
    aliases = {
        "saint-andrew": "st-andrew",
        "st-andrews": "st-andrew",
        "st-andrew-s-day": "st-andrew",
        "st-andrews-day": "st-andrew",
        "saint-george": "st-george",
        "st-georges": "st-george",
        "st-george-s-day": "st-george",
        "st-georges-day": "st-george",
    }
    key = aliases.get(key, key)
    return key if key in FEASTS else None


def preview(name, day, entries, assets, calendar):
    key = slug(name)
    if not key:
        raise ValueError("enter a feast name or a key printed by --list")
    for entry in entries:
        if entry.key == key:
            return entry
    # Named previews work outside the feast day. Prefer an exact title to a
    # substring and never silently pick between saints with similar names.
    found = {}
    for _, entry in find_entries(day.year, key, assets, calendar):
        if entry.key == key:
            return entry
        found.setdefault(entry.name, entry)
    if len(found) == 1:
        return next(iter(found.values()))
    if found:
        raise ValueError(
            f"several matches for {name!r}; use --find to see their full names"
        )
    raise ValueError(
        f"no matching observance in {day.year}; try --find with part of the name"
    )
