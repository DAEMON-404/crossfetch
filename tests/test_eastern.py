from datetime import date, timedelta
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
from crossfetch_eastern import eastern_observances


def entries(stamp, tradition):
    return [row for row in eastern_observances(date.fromisoformat(stamp), ROOT / "assets")
            if row[1].startswith(tradition)]


class EasternCalendarTests(unittest.TestCase):
    def test_pascha_and_pentecost(self):
        for stamp in ("2025-04-20", "2026-04-12", "2027-05-02"):
            for tradition in ("Eastern Orthodox", "Coptic Orthodox"):
                self.assertEqual(entries(stamp, tradition)[0][2], "easter")
                pentecost = date.fromisoformat(stamp) + timedelta(days=49)
                self.assertEqual(entries(pentecost.isoformat(), tradition)[0][2], "pentecost")
        self.assertFalse(any(r[2] == "easter" for r in entries("2026-04-05", "Eastern Orthodox")))

    def test_christmas_calendars_and_century(self):
        for stamp, label in (("2026-12-25", "Gregorian fixed"), ("2027-01-07", "Julian fixed"),
                             ("2101-01-08", "Julian fixed")):
            title, source, theme = entries(stamp, "Eastern Orthodox")[0]
            self.assertIn("Nativity", title)
            self.assertIn(label, source)
            self.assertEqual(theme, "christmas")
        for stamp in ("2027-01-07", "2028-01-07", "2028-01-08"):
            self.assertEqual(entries(stamp, "Coptic Orthodox")[0][2], "christmas")

    def test_coptic_leap_day(self):
        for stamp in ("2026-09-11", "2027-09-12"):
            self.assertIn("Nayrouz", entries(stamp, "Coptic Orthodox")[0][0])
        self.assertIn("Thanksgiving", entries("2027-09-11", "Coptic Orthodox")[0][0])

    def test_greek_george_transfer(self):
        self.assertTrue(any("transferred" in name and theme == "st-george"
                            for name, _, theme in entries("2027-05-03", "Eastern Orthodox")))
        self.assertFalse(any(theme == "st-george" for _, _, theme in entries("2027-04-23", "Eastern Orthodox")))
        self.assertEqual(entries("2026-04-23", "Eastern Orthodox")[0][2], "st-george")

    def test_minor_feasts_and_local_dates(self):
        def includes(stamp, title, source):
            return any(title in name and source in label
                       for name, label, _ in entries(stamp, "Eastern Orthodox"))

        self.assertTrue(includes("2026-11-07", "Raphael", "Greek"))
        self.assertTrue(includes("2026-05-07", "Alexis Toth", "civil date"))
        self.assertFalse(includes("2026-05-20", "Alexis Toth", "Julian fixed"))
        self.assertTrue(any("Nineveh" in name for name, _, _ in entries("2026-02-02", "Coptic Orthodox")))

    def test_geez_calendars(self):
        for tradition, cross, timkat in (("Ethiopian", "Meskel", "Timkat"), ("Eritrean", "Mesqel", "Timqet")):
            for stamp in ("2026-09-27", "2027-09-28"):
                self.assertIn(cross, entries(stamp, tradition)[0][0])
            for stamp in ("2026-01-19", "2028-01-20"):
                self.assertIn(timkat, entries(stamp, tradition)[0][0])
            self.assertEqual(entries("2028-01-07", tradition)[0][2], "christmas")
            self.assertEqual(entries("2026-04-12", tradition)[0][2], "easter")
        self.assertTrue(any("Aregawi" in row[0] for row in entries("2026-10-24", "Ethiopian")))
        self.assertFalse(any("Aregawi" in row[0] for row in entries("2026-10-24", "Eritrean")))

    def test_patron_art_and_other_saints_on_same_date(self):
        rows = entries("2026-11-30", "Eastern Orthodox")
        self.assertEqual([(name, art) for name, _, art in rows if art == "st-andrew"],
                         [("Holy Apostle Andrew the First Called", "st-andrew")])
        self.assertTrue(any("Frumentius" in name and art == "bishop" for name, _, art in rows))

    def test_daily_coverage(self):
        for n in range(366):
            day = date(2028, 1, 1) + timedelta(days=n)
            rows = eastern_observances(day, ROOT / "assets")
            self.assertTrue(any(s.startswith("Eastern Orthodox") for _, s, _ in rows), day)
            self.assertTrue(any(s.startswith("Coptic Orthodox") for _, s, _ in rows), day)


if __name__ == "__main__":
    unittest.main()
