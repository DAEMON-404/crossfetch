# daemon-tool
"""Crossfetch's Western church calendar. All dates are local civil dates."""

from datetime import date, timedelta
from typing import NamedTuple


class Feast(NamedTuple):
    name: str
    accents: tuple
    verse: str


FEASTS = {
    "st-andrew": Feast("St Andrew the Apostle · Scotland", ("saltire", "snow"), "Follow me, and I will make you fishers of men. — Matthew 4:19"),
    "st-george": Feast("St George the Martyr · England", ("crossred", "snow"), "Be thou faithful unto death, and I will give thee a crown of life. — Revelation 2:10"),
    "christmas": Feast(
        "Christmas",
        ("snow", "scarlet", "evergreen"),
        "For unto you is born this day a Saviour — Luke 2:11",
    ),
    "epiphany": Feast(
        "Epiphany", ("gold", "iris", "snow"), "We have seen his star in the east — Matthew 2:2"
    ),
    "ash-wednesday": Feast(
        "Ash Wednesday",
        ("iris", "muted", "snow"),
        "Dust thou art, and unto dust shalt thou return — Genesis 3:19",
    ),
    "palm-sunday": Feast(
        "Palm Sunday",
        ("evergreen", "gold", "foam"),
        "Blessed is he that cometh in the name of the Lord — Mark 11:9",
    ),
    "good-friday": Feast(
        "Good Friday", ("scarlet", "rose", "muted"), "It is finished — John 19:30"
    ),
    "easter": Feast("Easter", ("gold", "snow"), "He is not here: for he is risen — Matthew 28:6"),
    "ascension": Feast(
        "Ascension", ("foam", "snow", "gold"), "He was received up into heaven — Mark 16:19"
    ),
    "pentecost": Feast(
        "Pentecost",
        ("scarlet", "gold", "snow"),
        "And they were all filled with the Holy Ghost — Acts 2:4",
    ),
    "all-saints": Feast(
        "All Saints", ("gold", "iris", "snow"), "Blessed are the pure in heart — Matthew 5:8"
    ),
}


def easter(year):
    """Gregorian computus (Meeus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    weekday = (32 + 2 * e + 2 * i - h - k) % 7
    correction = (a + 11 * h + 22 * weekday) // 451
    month, day = divmod(h + weekday - 7 * correction + 114, 31)
    return date(year, month, day + 1)


PATRONS = {(11, 30): "st-andrew", (4, 23): "st-george"}


def calendar_day(day):
    """Return the feast key (if any), season name and season accents."""
    pascha = easter(day.year)
    offset = (day - pascha).days
    feast = {
        -46: "ash-wednesday",
        -7: "palm-sunday",
        -2: "good-friday",
        0: "easter",
        39: "ascension",
        49: "pentecost",
    }.get(offset)
    feast = feast or {(12, 25): "christmas", (1, 6): "epiphany", (11, 1): "all-saints"}.get((day.month, day.day))
    feast = feast or PATRONS.get((day.month, day.day))
    # The first Sunday of Advent falls between November 27 and December 3.
    nov27 = date(day.year, 11, 27)
    advent = nov27 + timedelta(days=(6 - nov27.weekday()) % 7)
    if (day.month, day.day) >= (12, 25) or (day.month, day.day) <= (1, 5):
        return feast, "Christmastide", FEASTS["christmas"].accents
    if day >= advent:
        return feast, "Advent", ("iris", "rose", "foam")
    if -46 <= offset < -7:
        return feast, "Lent", ("iris", "muted", "rose")
    if -7 <= offset < 0:
        return feast, "Holy Week", ("scarlet", "rose", "muted")
    if 0 <= offset <= 49:
        return feast, "Eastertide", FEASTS["easter"].accents
    return feast, "", ()
