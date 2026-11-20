"""Check national-calendar transfers and Easter-dependent Armenian commemorations."""
import sys
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))

from crossfetch_other import catalogue, other_observances, year_calendar


ASSETS = ROOT / "assets"


def names(day, group):
    return {name: art for name, label, art in other_observances(date.fromisoformat(day), ASSETS)
            if label.startswith(group)}


class OtherCalendars(unittest.TestCase):
    def test_anglican_easter_transfers(self):
        self.assertNotIn("St George, patron of England", names("2025-04-23", "Anglican"))
        self.assertEqual(names("2025-04-28", "Anglican")["St George, patron of England"], "st-george")
        self.assertIn("Mark the Evangelist", names("2025-04-29", "Anglican"))
        self.assertNotIn("Annunciation to the Virgin Mary", names("2024-03-25", "Anglican"))
        self.assertIn("Annunciation to the Virgin Mary", names("2024-04-08", "Anglican"))
        self.assertIn("Annunciation to the Virgin Mary", names("2008-03-31", "Anglican"))
        self.assertIn("Joseph of Nazareth", names("2008-04-01", "Anglican"))

    def test_anglican_names_and_advent(self):
        self.assertIn("Week of Prayer for Christian Unity", names("2027-01-25", "Anglican"))
        self.assertNotIn("Week of Prayer for Christian Unity", names("2027-01-26", "Anglican"))
        self.assertIn("William Wilberforce, Olaudah Equiano and Thomas Clarkson",
                      names("2026-07-30", "Anglican"))
        self.assertEqual(names("2025-12-01", "Anglican")["St Andrew the Apostle"], "st-andrew")
        self.assertNotIn("St Andrew the Apostle", names("2025-11-30", "Anglican"))
        self.assertIn("Edmund, King of the East Angles and Martyr", names("2026-11-20", "Anglican"))
        self.assertIn("Charles I, King and Martyr", names("2026-01-30", "Anglican"))
        self.assertIn("Nicholas Ridley and Hugh Latimer", names("2026-10-16", "Anglican"))
        self.assertIn("Gregory of Nyssa and Macrina", names("2026-07-19", "Anglican"))
        self.assertIn("Thomas More and John Fisher", names("2026-07-06", "Anglican"))
        self.assertFalse(any("Accession" in name for name in names("2026-09-08", "Anglican")))

    def test_lcms_distinct_lectionaries(self):
        self.assertIn("Visitation of Mary (three-year lectionary)", names("2027-05-31", "Lutheran"))
        self.assertIn("Visitation of Mary (one-year lectionary)", names("2027-07-02", "Lutheran"))
        self.assertIn("Johann Sebastian Bach", names("2027-07-28", "Lutheran"))
        self.assertIn("Reformation Day", names("2027-10-31", "Lutheran"))
        self.assertEqual(names("2025-11-30", "Lutheran")["St Andrew the Apostle"], "st-andrew")

    def test_armenian_calendar(self):
        samples = {
            "2026-01-31": "St Sarkis, his son Martiros and their companions",
            "2026-02-12": "St Vartan and his companions (Vartanants)",
            "2026-04-24": "Holy Martyrs of the Armenian Genocide",
            "2026-06-01": "St Hripsime and her companions",
            "2025-07-27": "Transfiguration of Christ (Vardavar)",
            "2026-07-12": "Transfiguration of Christ (Vardavar)",
            "2027-07-04": "Transfiguration of Christ (Vardavar)",
            "2026-08-16": "Assumption of Mary and blessing of grapes",
            "2026-09-13": "Exaltation of the Holy Cross (Khachverats)",
            "2026-09-26": "St George (Kevork), Adauctus and Romanos the Melodist",
            "2026-11-07": "Holy Archangels Michael and Gabriel",
        }
        for day, title in samples.items():
            with self.subTest(day=day):
                self.assertIn(title, names(day, "Armenian"))

    def test_catalogue_is_complete_and_each_rule_has_art(self):
        rows = catalogue(ASSETS)
        counts = Counter(r[0] for r in rows)
        self.assertEqual(sum(counts[k] for k in ("an", "af", "ap")), 252)
        self.assertEqual(counts["lc"], 81)
        self.assertEqual(len({tuple(row) for row in rows}), len(rows))
        year = year_calendar(2027, ASSETS)
        self.assertEqual(sum(map(len, year.values())), len(rows) + 7)
        for _, _, art, _ in rows:
            self.assertTrue((ASSETS / "holidays" / (art + ".gz")).is_file(), art)


if __name__ == "__main__":
    unittest.main()
