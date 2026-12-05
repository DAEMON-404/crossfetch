# Orthodox church calendars

Crossfetch reads bundled calendar data from disk. The `orthodox` selection covers Eastern Orthodox feasts and saints. The `coptic`, `ethiopian` and `eritrean` selections cover three Oriental Orthodox churches, each with its own observances.

## Reading the dates

- **Gregorian fixed** means the feast is assigned to that month and day in the Gregorian calendar. **Julian fixed** gives its corresponding civil day for old-calendar parishes. For example, Julian December 25 falls on January 7 in 2027 and January 8 in 2101. Gregorian-fixed dates follow the upstream Gregorian convention, which agrees with Revised Julian dates in current practice.
- **Greek** and **Slavic** identify traditions distinguished in the source. The Greek series reflects Antiochian and Greek Orthodox Archdiocese of America calendars. The Slavic series reflects the Orthodox Church in America and the Russian Orthodox Church Outside Russia. Modern commemorations explicitly assigned to the same civil date in both calendars appear once under **civil date**. [Orthocal's description of its sources and coverage](https://orthocal.info/about/)
- **Paschal cycle** follows Easter calculated with the Julian computus. In 2026, Orthodox Palm Sunday falls on April 5 and Pascha on April 12. The Greek celebration of St George moves to Bright Monday if April 23 falls on or before Pascha. The search results also identify its nominal feast date. [Greek Orthodox Archdiocese of America](https://www.goarch.org/chapel/saints?contentid=29)
- **Alexandrian calendar** follows the Coptic Synaxarium through twelve 30-day months and a thirteenth month of five or six days. The index contains a commemoration for every native date, including the sixth day of the short month in leap years. In the year following a Coptic leap year, Nativity celebrations fall on both 28 and 29 Kiahk. [Coptic Orthodox Diocese of the Midlands](https://ukmidcopts.org/coptic/calendar/) · [Coptic Orthodox Diocese of Los Angeles](https://www.lacopts.org/news/festal-message-for-the-feast-of-the-nativity-2024/)
- **Ge’ez calendar** appears with the Ethiopian Orthodox Tewahedo or Eritrean Orthodox Tewahdo label. Both celebrate Meskel or Mesqel on 17 Meskerem and Timkat or Timqet on 11 Tir. These fall on September 27 and January 19 in 2026, and September 28, 2027 and January 20, 2028 in the next leap cycle. The selections include each church’s local names for the Paschal feasts. [Ethiopian Orthodox Tewahedo Church calendar](https://www.ethiopianorthodox.org/english/calendar.html) · [Eritrean Orthodox Tewahdo Church diocesan calendar](https://english.eritreantewahdo.org/wp-content/uploads/2021/08/Holidays-Church-Calendar.pdf)

The indexes describe recurring commemorations in modern church calendars. A lookup for an earlier year projects this calendar backwards. Local patronal celebrations, transfers decreed by individual bishops, service readings and fasting dispensations can vary by parish and year.

## Sources and rebuilding

The Eastern Orthodox index draws feast names and saint or group headings from the calendar and commemoration fixtures in Orthocal. Its weekday rules include the two councils of fathers, Demetrius Saturday, the Holy Unmercenaries, the Sunday of the Forefathers, the New Martyrs of Russia and St Raphael of Brooklyn. [Pinned Orthocal fixtures](https://github.com/brianglass/orthocal-python/tree/63f5aa7acaff1422bbb40c0e0a1b29aca05bbb0e/fixtures)

The Coptic index includes 697 nonempty feast and saint headings from the Synaxarium across 366 native dates. Randogoth's source credits St George Coptic Orthodox Church, Chicago, for the English translation. Crossfetch also calculates the major movable feasts and the opening of Jonah's Fast, Great Lent and the Apostles’ Fast. [Coptic Synaxarium source](https://code.randogoth.com/randogoth/coptic-synaxarium) · [Coptic church calendar for 2026](https://copticchurch.net/calendar/feasts/2026)

The hand-maintained Ge’ez feast table contains 37 Ethiopian fixed dates, six monthly commemorations, and separate rules for Nativity and the Paschal cycle. It includes the Ethiopian monastic commemorations of Gebre Menfes Kidus, Aregawi, Kiros and Tekle Haymanot. The Eritrean selection follows the diocese's published feasts and fasts, including Mesqel, Timqet and Tinsa’ie. [Ethiopian cathedral annual feasts](https://stmaryeotctoronto.com/services) · [Eritrean diocesan feasts](https://english.eritreantewahdo.org/fasts-feasts/)

The importer reads the Git objects at the two revisions pinned in the script. From the Crossfetch checkout, use Git and Python 3 to reproduce the bundled archive.

```sh
git clone https://github.com/brianglass/orthocal-python /tmp/crossfetch-orthocal
git clone https://code.randogoth.com/randogoth/coptic-synaxarium.git /tmp/crossfetch-coptic
python3 tools/import_eastern_calendar.py /tmp/crossfetch-orthocal /tmp/crossfetch-coptic
python3 -m unittest discover -s tests -p test_eastern.py
```

The downloaded sources are only needed for rebuilding. The installed archive carries a companion file with source credits and license notices. [Eastern calendar notices](../assets/calendar/eastern-NOTICES.txt)
