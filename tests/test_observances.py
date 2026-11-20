"""Exercise collisions, named previews, national flags and the offline CLI."""

import os
import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))

from crossfetch_calendar import FEASTS
from crossfetch_observances import PALETTES, day_entries, highlight, year_days

ASSETS = ROOT / "assets"


def cli(*args, calendar="all"):
    env = dict(os.environ, CROSSFETCH_CALENDAR=calendar, PYTHONUTF8="1")
    return subprocess.run(
        [sys.executable, str(ROOT / "bin/crossfetch"), *args],
        env=env,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


class ObservanceTests(unittest.TestCase):
    def test_featured_patron_flags_and_readings(self):
        for day, name, verse, colors in (
            ("2026-04-23", "st-george", "Revelation 2:10", ("crossred", "snow")),
            ("2026-11-30", "st-andrew", "Matthew 4:19", ("saltire", "snow")),
        ):
            selected = date.fromisoformat(day)
            record = highlight(selected, day_entries(selected, ASSETS))
            self.assertEqual((record.art, record.accents), (name, colors))
            result = cli("--verse", "--holiday", name)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(verse, result.stdout)
            self.assertNotIn("\x1b", result.stdout)
        self.assertIn("Scotland", cli("--holiday", "St Andrew’s Day", "--logo").stdout)
        self.assertIn("England", cli("--holiday", "Saint George", "--logo").stdout)

    def test_easter_and_patron_collision_keeps_both(self):
        day = date(2000, 4, 23)
        rows = day_entries(day, ASSETS, "featured")
        self.assertEqual([row.art for row in rows], ["easter", "st-george"])
        self.assertEqual(highlight(day, rows).art, "easter")

    def test_pascha_precedes_a_featured_patron_in_the_combined_calendar(self):
        day = date(2090, 4, 23)
        rows = day_entries(day, ASSETS)
        self.assertIn("st-george", [row.art for row in rows])
        self.assertEqual(highlight(day, rows).art, "easter")

    def test_holy_friday_precedes_friday_in_the_easter_octave(self):
        day = date(2026, 4, 10)
        rows = day_entries(day, ASSETS)
        self.assertIn("within the Octave of Easter", " ".join(row.name for row in rows))
        self.assertEqual(highlight(day, rows).art, "good-friday")

    def test_local_names_found_by_english_feast_without_matching_source_prefix(self):
        for calendar, feast, title in (
            ("coptic", "Easter", "Resurrection"),
            ("orthodox", "Christmas", "Nativity of Christ"),
            ("armenian", "Easter", "Zadig"),
            ("orthodox", "Easter", "Holy Pascha"),
        ):
            result = cli("--date", "2026-01-01", "--find", feast, calendar=calendar)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(title, result.stdout)
            self.assertLess(len(result.stdout.splitlines()), 80)

    def test_baptism_reading_on_timkat(self):
        result = cli("--calendar", "ethiopian", "--date", "2026-01-19", "--verse")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Mark 1:11", result.stdout)
        self.assertIn("Timkat", result.stdout)

    def test_eclipse_and_featured_calendar(self):
        self.assertFalse(day_entries(date(2026, 7, 10), ASSETS, "featured"))
        self.assertIn(
            "●", cli("--logo", "--holiday", "eclipse", "--date", "2026-12-25").stdout
        )
        self.assertIn(
            "0 calendar entries",
            cli("--list", "--date", "2026-07-10", calendar="featured").stdout,
        )

    def test_calendar_filters_and_annual_search(self):
        day = date(2027, 5, 2)
        result = cli("--calendar", "orthodox", "--date", day.isoformat(), "--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Pascha", result.stdout)
        self.assertNotIn("[Coptic", result.stdout)
        result = cli("--date", "2026-01-01", "--find", "George", calendar="featured")
        self.assertIn("2026-04-23  St George", result.stdout)
        self.assertEqual(cli("--list", "--holiday", "st-george").returncode, 2)
        self.assertEqual(cli("--verse", calendar="unknown").returncode, 2)

    def test_every_2028_date_has_a_renderable_entry(self):
        available = set(FEASTS) | set(PALETTES)
        seen = set()
        days = 0
        for day in year_days(2028):
            rows = day_entries(day, ASSETS)
            self.assertTrue(rows, day)
            self.assertEqual(len(rows), len(set(rows)), day)
            for row in rows:
                self.assertTrue(row.key and row.source, row)
                self.assertIn(row.art, available, row)
                seen.add(row.art)
            days += 1
        self.assertEqual(days, 366)
        self.assertEqual(seen, available)
        for key in available:
            self.assertTrue((ASSETS / "holidays" / (key + ".gz")).is_file(), key)


if __name__ == "__main__":
    unittest.main()
