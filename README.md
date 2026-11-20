# Crossfetch

![Gruvpine theme](docs/badges/theme.svg) ![Offline calendar](docs/badges/calendar.svg) ![Python 3.9+](docs/badges/python.svg) [![MIT license](docs/badges/license.svg)](LICENSE)

Crossfetch puts your system stats beside a Gruvpine solar eclipse or an animated scene for the day’s Christian observance. A Bible verse and its reference appear underneath. The dashboard, calendar and artwork run offline on Python 3.9 or later.

![Crossfetch running on macOS with the full Gruvpine eclipse and system dashboard](docs/screenshots/dashboard.png)

## Saints’ days

| St Andrew · 30 November · Scotland | St George · 23 April · England |
| --- | --- |
| ![Scottish Saltire waving above the St Andrew’s Day reading](docs/screenshots/st-andrew.gif) | ![English flag waving above the St George’s Day reading](docs/screenshots/st-george.gif) |
| `crossfetch --holiday st-andrew` · [Still screenshot](docs/screenshots/st-andrew.png) | `crossfetch --holiday st-george` · [Still screenshot](docs/screenshots/st-george.png) |

The Scottish Saltire flies in blue and white with Matthew 4:19. England’s red cross flies on white with Revelation 2:10. Other saints share artwork according to their commemoration. Apostles have a fishing boat, martyrs a palm, bishops a crozier and Gospel book, and monastics a monastery at dusk. A votive lantern, a star over the sea and a ringing bell complete the set.

[![Still gallery of the flags and seven saints’ day scenes](docs/screenshots/saints-gallery.png)](docs/screenshots/saints-gallery.gif)

[Play the animated saints’ gallery](docs/screenshots/saints-gallery.gif)

## The church calendar

`crossfetch --list` prints everyone commemorated today in the bundled calendars, with the church or region beside each entry. A day can have many entries. The dashboard shows one. Easter and Pascha have first place, then Good Friday and the featured observances. A feast takes precedence over secondary uses of its artwork, such as a weekday in the Easter octave. On other days, the highlight rotates between the traditions with an entry. Choose a tradition to use its calendar.

| Command | What it shows |
| --- | --- |
| `crossfetch --calendar catholic --list` | Today’s General Roman and regional Catholic entries. |
| `crossfetch --calendar orthodox --list --date 2027-05-02` | Eastern Orthodox Pascha, alongside the fixed-calendar saints. |
| `crossfetch --calendar coptic --list` | Coptic feasts and saints on the Alexandrian calendar. |
| `crossfetch --calendar ethiopian --find Timkat` | The Ethiopian Orthodox feast of Christ’s baptism. |
| `crossfetch --calendar eritrean --list` | Eritrean Orthodox Tewahedo observances included for the day. |
| `crossfetch --calendar anglican --find George` | Matching Church of England entries and their dates this year. |
| `crossfetch --calendar armenian --list` | Armenian Apostolic observances included for the day. |
| `crossfetch --calendar lutheran --list` | Lutheran Church—Missouri Synod festivals and commemorations. |
| `crossfetch --holiday eclipse` | The original Gruvpine eclipse with the daily verse. |
| `crossfetch --verse` | The highlighted observance and Bible reading on their own. |

Use `--date YYYY-MM-DD` to preview another day or set the year for `--find`. Copy a name or key from `--list` into `--holiday` to replay its scene. Set `CROSSFETCH_CALENDAR` in your shell profile to remember a tradition. Set it to `featured` for the eclipse on ordinary days and the eleven featured scenes on their dates. The default, `all`, can show a saint every day. Dates use the machine’s local time.

The offline Roman Catholic index includes 1,099 distinct commemorations across 107 editions. The Eastern Orthodox index covers Greek and Slavic observances on Gregorian and Julian fixed calendars, alongside the Paschal cycle. The Coptic Synaxarium includes 697 feast and saint headings across all 366 possible Coptic dates.

The editions have different rules for fixed dates, Easter and moving a saint’s feast. For example, Crossfetch’s featured St George falls on 23 April. A church calendar can list the transferred celebration on another date. Coverage follows the published calendars below. Individual parishes, dioceses and religious orders also keep local commemorations.

* [Roman Catholic sources and regional editions](docs/calendar-western.md)
* [Eastern, Coptic, Ethiopian and Eritrean Orthodox sources and date rules](docs/calendar-eastern.md)
* [Anglican, Lutheran and Armenian Apostolic sources](docs/calendar-other.md)

| Ethiopian Timkat · Christ’s baptism | Armenian Vardavar · the Transfiguration |
| --- | --- |
| [![Timkat and Mark 1:11 on an Ethiopian Orthodox dashboard](docs/screenshots/timkat.png)](docs/screenshots/timkat.gif) | [![Vardavar on an Armenian Apostolic dashboard](docs/screenshots/vardavar.png)](docs/screenshots/vardavar.gif) |
| [Play Timkat](docs/screenshots/timkat.gif) | [Play Vardavar](docs/screenshots/vardavar.gif) |

## Feast-day animations

The first interactive dashboard for the highlighted feast plays its animation. Later terminals show the still scene and verse. In compact mode the animation plays before the stats. A keypress skips motion, `--static` skips it from the start, and a manual preview leaves the first automatic showing available. The daily reading rotates through 32 Bible excerpts. Featured scenes have their own readings. The automatic first showing and manual replay were inspired by HyFetch. [HyFetch animation source](https://github.com/hykilpikonna/hyfetch/blob/master/crates/hyfetch/src/bin/hyfetch.rs)

| Easter · gold and white | Christmas · white, red and green |
| --- | --- |
| ![Sunrise over the empty tomb with Matthew 28:6](docs/screenshots/easter.gif) | ![Snow falling around a decorated fir with Luke 2:11](docs/screenshots/christmas.gif) |
| `crossfetch --holiday easter` | `crossfetch --holiday christmas` |

[![All nine major feast scenes, from Epiphany’s travelling star to Christmas snow](docs/screenshots/feasts-gallery.png)](docs/screenshots/feasts-gallery.gif)

[Play the animated feast gallery](docs/screenshots/feasts-gallery.gif)

## Install

On macOS, Linux or WSL, run the following with Python 3.9 or later.

```sh
git clone https://gitlab.com/DAEMON-404/crossfetch.git
cd crossfetch
python3 install.py
export PATH="$HOME/.local/bin:$PATH"
crossfetch
```

The installer copies the command and calendar modules to `~/.local/bin` and the artwork, calendars and verses to `${XDG_CONFIG_HOME:-$HOME/.config}/crossfetch/assets`. Add the PATH line to your shell profile if needed. To update, run `git pull --ff-only` and `python3 install.py` in the checkout. To try it directly from the checkout, run `python3 bin/crossfetch`.

In Windows Terminal, clone the same repository and run these commands in PowerShell. The installer prints the directory to add to your user PATH.

```powershell
py -3 install.py
& "$env:LOCALAPPDATA\Crossfetch\bin\crossfetch.cmd"
```

## Show it when a terminal opens

Add the line for your shell to its interactive startup file. If that file already launches a fetch command, replace that line.

| Shell | File | Line |
| --- | --- | --- |
| zsh | `${ZDOTDIR:-$HOME}/.zshrc` | `[[ -t 1 ]] && command -v crossfetch >/dev/null && crossfetch` |
| bash | `~/.bashrc` | `[[ $- == *i* && -t 1 ]] && command -v crossfetch >/dev/null && crossfetch` |
| fish | `~/.config/fish/config.fish` | `status is-interactive; and isatty stdout; and type -q crossfetch; and crossfetch` |
| PowerShell | `$PROFILE` | `if (![Console]::IsOutputRedirected -and (Get-Command crossfetch -ErrorAction SilentlyContinue)) { crossfetch }` |

## Views

| Command | What you see |
| --- | --- |
| `crossfetch` | Today’s artwork and dashboard. At widths below 88 columns, the stats occupy one column. |
| `crossfetch --static` | The same display as a still. |
| `crossfetch --logo --loops 0` | The day’s artwork on its own. Press a key to end the animation. |
| `crossfetch --compact` | The stats column at any terminal width. |
| `crossfetch --private` | A shareable dashboard with a generic heading and the local IP hidden. |
| `crossfetch --plain` | Text labels for terminals without a Nerd Font. |

![The eclipse animation captured from Crossfetch](docs/screenshots/corona.gif)
![Compact Crossfetch dashboard in a narrow terminal](docs/screenshots/compact.png)

The screenshots are captures of the Mac command with `--private`. Stat rows depend on what the host exposes. macOS includes the chip’s performance and efficiency cores when available, Homebrew package counts, battery, uptime and installation age. Linux reads system and power-supply information from procfs and sysfs. Windows reports the processor, system model, memory, disk and uptime. Piped output and `NO_COLOR=1` produce plain text.

## Develop

```sh
python3 -m unittest discover -s tests -v
python3 tools/eclipse.py --frames | gzip -n > assets/eclipse.gz
```

The 37 × 19-cell artwork uses precomputed true-colour half blocks. In the wide dashboard, only the artwork column redraws during playback. Run `python3 tools/holiday_art.py` with Pillow installed to rebuild the feast-day frames. A Nerd Font supplies the small dashboard icons.
