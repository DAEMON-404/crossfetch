"""Rebuild the English fixed calendar from a saved Common Worship calendar page."""
import argparse
import calendar
from html import unescape
from pathlib import Path
import re


# A comma in the original may introduce a second person or a place name.
NAMES = {
    "Seraphim,": "Seraphim of Sarov",
    "Agnes,": "Agnes of Rome",
    "Charles, King and Martyr": "Charles I, King and Martyr",
    "Scholastica,": "Scholastica of Plombariola",
    "Valentine,": "Valentine of Rome",
    "Sigfrid,": "Sigfrid, Apostle of Sweden",
    "Felix, Bishop,": "Felix, Apostle to the East Angles",
    "Helena, Protector": "Helena of the Holy Places",
    "Lanfranc,": "Lanfranc of Canterbury",
    "Justin, Martyr": "Justin Martyr of Rome",
    "Alban, first Martyr": "Alban, first martyr of Britain",
    "Bonaventure,": "Bonaventure, Franciscan bishop",
    "Oswald,": "Oswald of Northumbria",
    "Dominic, Priest": "Dominic, founder of the Order of Preachers",
    "Laurence,": "Laurence of Rome",
    "Monica,": "Monica, mother of Augustine of Hippo",
    "Matthew, Apostle": "Matthew the Apostle and Evangelist",
    "Jerome, Translator": "Jerome, translator of Scripture",
    "Leonard, Hermit": "Leonard the Hermit",
    "Margaret, Queen of Scotland": "Margaret of Scotland",
    "Mechtild,": "Mechtild of Magdeburg",
    "Edmund, King of the East Angles": "Edmund, King of the East Angles and Martyr",
    "Cecilia,": "Cecilia of Rome",
    "Lucy, Martyr at Syracuse": "Lucy of Syracuse",
    "Stephen, Deacon": "Stephen the Protomartyr",
    "John, Apostle and Evangelist": "John the Apostle and Evangelist",
    "Perpetua,": "Perpetua, Felicity and their companions",
    "Henry, John,": "Henry Venn, John Venn and Henry Venn the younger",
    "Thomas More,": "Thomas More and John Fisher",
    "Gregory, Bishop of Nyssa": "Gregory of Nyssa and Macrina",
    "Mary, Martha": "Mary, Martha and Lazarus of Bethany",
    "William Wilberforce,": "William Wilberforce, Olaudah Equiano and Thomas Clarkson",
    "John Coleridge Patteson,": "John Coleridge Patteson and his companions",
    "Denys,": "Denys of Paris and his companions",
    "Nicholas Ridley,": "Nicholas Ridley and Hugh Latimer",
    "George, Martyr, Patron": "St George, patron of England",
    "Andrew the Apostle": "St Andrew the Apostle",
    "The Seven Martyrs of the Melanesian Brotherhood,": "Seven martyrs of the Melanesian Brotherhood",
    "Day of Intercession and Thanksgiving": "Prayer for the missionary work of the Church",
    "The Naming and Circumcision": "Naming and Circumcision of Jesus",
    "The Annunciation": "Annunciation to the Virgin Mary",
    "The Visit of": "Visitation of Mary to Elizabeth",
    "Richard, Bishop of Chichester": "Richard of Chichester",
    "Augustine, first Archbishop": "Augustine of Canterbury",
    "David, Bishop of Menevia": "David of Wales",
    "Patrick, Bishop,": "Patrick of Ireland",
    "Commemoration of the Faithful Departed": "All Souls’ Day",
}


def entry_name(full):
    for prefix, replacement in NAMES.items():
        if full.startswith(prefix):
            return replacement
    name, _, details = full.partition(",")
    see = re.match(r"\s*(?:first )?(?:Archbishop|Bishop|Abbot|Abbess) of ([^,]+)", details)
    if see and len(name.split()) == 1:
        return f"{name} of {see[1]}"
    return name.removeprefix("The ")


def illustration(full, featured):
    name = full.casefold()
    if name.startswith("george, martyr, patron"):
        return "st-george"
    if name.startswith("andrew the apostle"):
        return "st-andrew"
    if name.startswith("all saints"):
        return "all-saints"
    if "christmas" in name:
        return "christmas"
    if "epiphany" in name:
        return "epiphany"
    if any(word in name for word in ("martyr", "holy innocents", "beheading")):
        return "martyr"
    if "blessed virgin mary" in name:
        return "marian"
    if "apostle" in name or "the evangelist" in name or "conversion of paul" in name:
        return "apostle"
    if "bishop" in name:
        return "bishop"
    if any(word in name for word in ("abbot", "abbess", "monk", "hermit", "friar", "monastic")):
        return "monastic"
    return "feast" if featured else "saint"


def read_calendar(source):
    month = None
    rows = []
    pattern = r'<h[23]\b[^>]*>(.*?)</h[23]>|<p class="nl[12]"[^>]*>(.*?)</p>'
    for item in re.finditer(pattern, source, re.S):
        content = item[1] if item[1] is not None else item[2]
        value = " ".join(unescape(re.sub(r"<[^>]+>", "", content)).split())
        if item[1] is not None:
            month = list(calendar.month_name).index(value) if value in calendar.month_name and value else None
            continue
        if month is None:
            continue
        date_text, full = value.split(maxsplit=1)
        if full.startswith("Accession of King "):
            continue
        day, sep, end = date_text.partition("–")
        key = f"{month:02}-{int(day):02}" + (f"..{int(end):02}" if sep else "")
        featured = 'class="highlight"' in content
        grade = "ap" if featured and "<strong>" in content else "af" if featured else "an"
        rows.append((grade, key, illustration(full, featured), entry_name(full)))
    if {row[1][:2] for row in rows} != {f"{m:02}" for m in range(1, 13)} or len(rows) < 220:
        raise ValueError("incomplete Common Worship calendar")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "assets/calendar/other-anglican.tsv")
    options = parser.parse_args()
    rows = read_calendar(options.html.read_text(encoding="utf-8"))
    options.output.write_text("".join("\t".join(row) + "\n" for row in rows), encoding="utf-8")
