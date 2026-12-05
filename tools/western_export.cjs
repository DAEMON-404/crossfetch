/* Export the observed days for one (Easter date, leap status) combination.
 * Invoked by western_calendar.py using pinned, locally installed romcal packages. */
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const [moduleDir, manifestFile, outDir, ...years] = process.argv.slice(2);
const { Romcal } = require(path.join(moduleDir, 'romcal'));
const manifest = JSON.parse(fs.readFileSync(manifestFile, 'utf8'));

// These civic and lunar observances admit votive Masses in some proper calendars.
const civic = new Set([
  'canada_day', 'independence_day', 'labor_day', 'remembrance_day', 'thanksgiving_day',
  'waitangi_day', 'thanksgiving_mass_on_lunar_new_year_eve', 'eucharistic_celebration_on_lunar_new_year_day',
  'sunday_after_lunar_new_years_day',
]);
const namedTemporal = new Set([
  'ash_wednesday', 'palm_sunday_of_the_passion_of_the_lord', 'holy_monday', 'holy_tuesday',
  'holy_wednesday', 'holy_thursday', 'friday_of_the_passion_of_the_lord', 'holy_saturday',
  'divine_mercy_sunday', 'sunday_of_the_word_of_god', 'advent_1_sunday', 'advent_3_sunday', 'lent_4_sunday',
]);
const rankOrder = { SOLEMNITY: 0, FEAST: 1, MEMORIAL: 2, OPTIONAL_MEMORIAL: 3, COMMEMORATION: 4 };
const feastThemes = {
  nativity_of_the_lord: 'christmas', epiphany_of_the_lord: 'epiphany', ash_wednesday: 'ash-wednesday',
  palm_sunday_of_the_passion_of_the_lord: 'palm-sunday', friday_of_the_passion_of_the_lord: 'good-friday',
  easter_sunday: 'easter', ascension_of_the_lord: 'ascension', pentecost_sunday: 'pentecost',
  all_saints: 'all-saints', andrew_apostle: 'st-andrew', george_of_lydda_martyr: 'st-george',
};
const patronEdition = { andrew_apostle: 'scotland', george_of_lydda_martyr: 'england' };
const traditionalNames = { advent_1_sunday: 'First Sunday of Advent', advent_3_sunday: 'Gaudete Sunday', lent_4_sunday: 'Laetare Sunday' };

function theme(e) {
  if (feastThemes[e.id]) return feastThemes[e.id];
  if (/^(assumption_of|blessed_virgin_mary|immaculate_(heart|conception)|mary_mother|our_lady|queenship_of|visitation_of)|blessed_virgin_mary/.test(e.id)) return 'marian';
  if (/^easter_(monday|tuesday|wednesday|thursday|friday|saturday)$/.test(e.id)) return 'easter';
  const titles = new Set(e.titles || []);
  if (titles.has('APOSTLE') || /_apostle(s)?$/.test(e.id)) return 'apostle';
  if (titles.has('MARTYR') || /_martyrs?(_|$)/.test(e.id)) return 'martyr';
  if (titles.has('BISHOP') || titles.has('POPE') || /_(bishop|pope)$/.test(e.id)) return 'bishop';
  if (['MONK','ABBOT','ABBESS','RELIGIOUS','HERMIT','NUN'].some(t => titles.has(t))) return 'monastic';
  if (e.martyrology?.length || /^(Saint|Blessed)\b/.test(e.name)) return 'saint';
  return 'feast';
}

const editions = manifest.map(([label, pkg]) => {
  const cal = Object.values(require(path.join(moduleDir, pkg, 'cjs', 'en.js')))[0];
  const inputs = Object.fromEntries(Object.entries(cal.inputs).filter(([id]) => !civic.has(id)));
  // See the Edinburgh and England & Wales ordines in docs/calendar-western.md.
  // romcal dev.144 supplies the Easter-octave rule for George, but omits these
  // Sunday transfers for the two national patrons. Keep the octave rule last.
  for (const [saint, country] of Object.entries(patronEdition)) {
    inputs[saint] = inputs[saint].map(rule => {
      if (rule.fromCalendarId !== country) return rule;
      const exceptions = [ { ifIsDayOfWeek: 0, setDate: { addDay: 1 } } ];
      return { ...rule, dateExceptions: exceptions.concat(rule.dateExceptions || []) };
    });
  }
  return { label, id: cal.calendarName, calendar: { ...cal, inputs } };
});

function summarize(group) {
  const general = group.editions.has('general_roman');
  const patron = patronEdition[group.id];
  let regions;
  if (general) {
    regions = ['General Roman'];
    if (group.editions.has(patron)) regions.push(group.editions.get(patron));
  } else {
    // A national celebration applies in its dioceses unless the diocese displaces it.
    regions = [...group.editions.values()].filter(label =>
      !label.includes(' / ') || ![...group.editions.values()].includes(label.split(' / ')[0]));
    regions.sort();
  }
  return { id: group.id, name: group.name, label: 'Roman Catholic · ' + regions.join(', '), theme: group.theme,
    rank: group.rank, general };
}

async function exportYear(year) {
  const byDay = new Map();
  for (const edition of editions) {
    const days = await new Romcal({ localizedCalendar: edition.calendar }).generateCalendar(year);
    for (const [iso, entries] of Object.entries(days)) {
      const date = iso.slice(-5);
      if (!byDay.has(date)) byDay.set(date, new Map());
      const groups = byDay.get(date);
      for (const e of entries) {
        const rank = rankOrder[e.rank] ?? (namedTemporal.has(e.id) ? 0 : null);
        if (rank === null || civic.has(e.id) || e.id === 'blessed_virgin_mary_on_saturday') continue;
        if (!groups.has(e.id)) groups.set(e.id, { id: e.id, rank, editions: new Map(), namePriority: 3 });
        const group = groups.get(e.id);
        group.editions.set(edition.id, edition.label);
        group.rank = Math.min(rank, group.rank);
        const namePriority = edition.id === patronEdition[e.id] ? 0 : edition.id === 'general_roman' ? 1 : 2;
        if (namePriority < group.namePriority) {
          group.name = traditionalNames[e.id] || e.name;
          group.theme = theme(e);
          group.namePriority = namePriority;
        }
      }
    }
  }
  const result = {};
  for (const [date, groups] of byDay) {
    const items = [...groups.values()].map(summarize);
    items.sort((a,b) => a.rank - b.rank || Number(b.general) - Number(a.general) ||
      Number(Boolean(patronEdition[b.id])) - Number(Boolean(patronEdition[a.id])) || (a.id < b.id ? -1 : 1));
    if (items.length) result[date] = items.map(e => [e.id, e.name, e.label, e.theme]);
  }
  fs.writeFileSync(path.join(outDir, year + '.json'), JSON.stringify(result));
}
(async () => { for (const year of years) await exportYear(Number(year)); })().catch(error => { console.error(error); process.exitCode = 1; });
