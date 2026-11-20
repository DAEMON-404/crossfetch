# Roman Catholic saints and feasts

Crossfetch includes 1,099 distinct observances from the 107 English-language Roman Rite calendar editions published with romcal 3.0.0-dev.144. These cover the General Roman Calendar, geographical regions, countries, dioceses and a sanctuary. Examples include the Greek commemoration of Saint Spyridon, Japan’s martyrs, Mexico’s Saint Philip of Jesus and the North African proper calendars. Each entry identifies its calendar. The [upstream catalogue lists every edition](https://github.com/romcal/romcal/blob/2e14abacce219ff08df84f550f967db9743fe6c9/docs/calendar-plugins.md).

Dates follow the applicable calendar’s precedence, Sunday transfers and optional memorials. If several editions celebrate the same event on the same day, Crossfetch shows one entry. A General Roman label identifies an occurrence in the universal calendar. Local celebrations and transferred dates carry geographical labels. A national label includes its listed diocesan editions when both observe the same date. Solemnities and feasts precede memorials. Crossfetch gives the requested national patrons priority among celebrations of equal rank and scope.

The Scottish calendar moves Saint Andrew to Monday when 30 November falls on an Advent Sunday. In England, when 23 April falls between Palm Sunday and the Second Sunday of Easter inclusive, Saint George moves to the Monday after the Second Sunday of Easter. In 2000, Easter Day fell on 23 April and the English solemnity moved to 1 May. When 23 April is a Sunday in Eastertide after the octave, England observes Saint George on Monday 24 April. These Sunday rules supplement the pinned romcal data. [Edinburgh Catholic Cathedral, 1 December 2025](https://www.stmaryscathedral.co.uk/new-events/2025/12/1/masses-for-the-solemnity-of-st-andrew) · [Liturgy Office of England and Wales, April 2023](https://www.liturgyoffice.org.uk/Calendar/2023/Calendar-2023.pdf) · [romcal’s English proper calendar](https://github.com/romcal/romcal/blob/2e14abacce219ff08df84f550f967db9743fe6c9/rites/roman1969/src/calendars/countries/england/index.ts)

## Dates and coverage

The offline archive covers the 35 possible Gregorian Easter dates in both common and leap years. Each combination fixes the weekdays of all other dates and the dates of the Advent and Easter cycles. Crossfetch uses the year’s Easter date and leap status to select one of the 70 layouts. These are projections of the bundled contemporary rules, including when used with dates before the modern Roman Rite. Local decrees, additional religious orders, new canonizations and local variations outside these editions can have different calendars. Named feasts and saints appear alongside selected named liturgical days, including Ash Wednesday, Holy Week, Divine Mercy Sunday and Gaudete Sunday. Ordinary ferial days and national or lunar civic holidays are omitted.

## Rebuilding the archive

Run the following from the repository root using Python 3, Node.js and npm. The tool downloads the pinned package list and npm releases, builds the 70 layouts, and writes the compressed archive. Crossfetch itself reads the bundled archive using the Python standard library.

```sh
python3 tools/western_calendar.py
```

A local romcal checkout and matching installed npm packages can be reused with `--romcal-source` and `--node-modules`. The archive includes its upstream revision, edition names and coverage count in `sources.json`. The romcal data is redistributed under the [upstream MIT licence](../assets/calendar/western-LICENSE.txt).
