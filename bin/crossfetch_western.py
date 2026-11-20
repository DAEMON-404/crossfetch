# daemon-tool
"""Observed saints and feasts from the General Roman and particular calendars."""

import calendar
import json
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

from crossfetch_calendar import easter


@lru_cache(maxsize=8)
def _table(archive_path, member):
    with ZipFile(archive_path) as archive:
        return json.loads(archive.read(member))


def western_observances(day, assets_dir):
    """Return ranked (feast, calendar, theme) tuples for a civil date."""
    archive = Path(assets_dir) / "calendar" / "western.zip"
    signature = f"{int(calendar.isleap(day.year))}-{easter(day.year):%m-%d}"
    catalog = _table(archive, "catalog.json")
    indexes = _table(archive, signature + ".json")
    return [tuple(catalog[i]) for i in indexes.get(day.strftime("%m-%d"), ())]
