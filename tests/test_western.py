"""Check national transfers, grouped editions, date coverage and the published archive."""

import calendar
import json
import sys
import unittest
from datetime import date
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))

from crossfetch_calendar import easter
from crossfetch_western import western_observances


def entries(day):
    return western_observances(date.fromisoformat(day), ROOT / "assets")


class WesternCalendarTests(unittest.TestCase):
    def test_principal_patrons(self):
        for day, country, art in [
            ("2000-05-01", "England", "st-george"),  # 23 April was Easter Day itself
            ("2025-04-28", "England", "st-george"),  # Easter octave displaced the feast
            ("2023-04-24", "England", "st-george"),  # Sunday after the Easter octave
            ("2026-04-23", "England", "st-george"),
            ("2025-12-01", "Scotland", "st-andrew"),  # Advent Sunday
            ("2026-11-30", "Scotland", "st-andrew"),
        ]:
            with self.subTest(day=day):
                name, region, theme = entries(day)[0]
                self.assertEqual(art, theme, name)
                self.assertIn(country, region)
        self.assertFalse(
            any(theme == "st-andrew" for _, _, theme in entries("2025-11-30"))
        )
        self.assertFalse(
            any(theme == "st-george" for _, _, theme in entries("2025-04-23"))
        )

    def test_national_epiphany_and_grouping(self):
        sunday = [row for row in entries("2026-01-04") if row[2] == "epiphany"]
        self.assertEqual(1, len(sunday))
        self.assertIn("United States", sunday[0][1])
        self.assertNotIn("General Roman", sunday[0][1])
        self.assertIn("General Roman", entries("2026-01-06")[0][1])

    def test_international_saints_and_civic_exclusions(self):
        self.assertTrue(
            any(
                "Philip of Jesus" in n and "Mexico" in r
                for n, r, _ in entries("2026-02-05")
            )
        )
        self.assertTrue(
            any("Spyridon" in n and "Greece" in r for n, r, _ in entries("2026-12-12"))
        )
        with ZipFile(ROOT / "assets/calendar/western.zip") as archive:
            catalog = json.loads(archive.read("catalog.json"))
            names = " ".join(row[0] for row in catalog).casefold()
            for civic in [
                "lunar new year",
                "thanksgiving day",
                "independence day",
                "canada day",
                "waitangi day",
            ]:
                self.assertNotIn(civic, names)

    def test_every_gregorian_layout_including_extreme_dates(self):
        with ZipFile(ROOT / "assets/calendar/western.zip") as archive:
            sources = json.loads(archive.read("sources.json"))
            self.assertEqual(107, len(sources["editions"]))
            self.assertGreater(sources["observance_count"], 1000)
            signatures = {
                f"{int(calendar.isleap(y))}-{easter(y):%m-%d}.json"
                for y in range(1, 10000)
            }
            self.assertEqual(70, len(signatures))
            self.assertTrue(signatures.issubset(archive.namelist()))
        for year in (1, 1799, 1900, 2000, 2100, 2400, 9999):
            self.assertEqual(
                "easter", western_observances(easter(year), ROOT / "assets")[0][2]
            )


if __name__ == "__main__":
    unittest.main()
