# Crossfetch

![Gruvpine theme](docs/badges/theme.svg) ![Python 3.9+](docs/badges/python.svg) [![MIT license](docs/badges/license.svg)](LICENSE)

A solar eclipse glows beside your system stats when you open a terminal. The corona moves for one second, a bead of sunlight travels around the rim, and the dashboard settles into your scrollback. A daily Bible verse and its reference sit beneath the dashboard. On Christian holidays, a feast-day scene takes the eclipse’s place. The installed command uses Python’s standard library.

![Crossfetch running on macOS with the full Gruvpine eclipse and system dashboard](docs/screenshots/dashboard.png)

## The church calendar

The first interactive dashboard on each feast day plays a two-second animation. Open another terminal that day and you’ll see the holiday colours, still artwork in the wide layout, and the same verse. In compact mode, the animation gets its own screen before the stats appear. A keypress skips the motion. Use `--holiday` to replay a scene at any time, including before the holiday.

| Easter · gold and white | Christmas · white, red and green |
| --- | --- |
| ![Sunrise over the empty tomb with Matthew 28:6](docs/screenshots/easter.gif) | ![Snow falling around a decorated fir with Luke 2:11](docs/screenshots/christmas.gif) |
| `crossfetch --holiday easter` | `crossfetch --holiday christmas` |

The other seven scenes are Epiphany’s travelling star, drifting ashes on Ash Wednesday, swaying fronds on Palm Sunday, the darkened sun on Good Friday, light rising through clouds on Ascension, flames on Pentecost, and a candle vigil on All Saints. Advent, Christmastide, Lent, Holy Week and Eastertide also change the dashboard accents between feasts. Dates follow the Western Gregorian calendar and your machine’s local date.

The daily reading rotates through 32 Bible excerpts bundled with Crossfetch. A feast supplies its own reading. Run `crossfetch --verse` to read it on its own. Previewing a holiday or using `--static` preserves its first automatic showing. The seasonal playback and manual replay are inspired by [HyFetch’s Pride Month animation](https://github.com/hykilpikonna/hyfetch/blob/master/crates/hyfetch/src/bin/hyfetch.rs).

## Install

On macOS, Linux or WSL, run the following with Python 3.9 or later.

```sh
git clone https://gitlab.com/DAEMON-404/crossfetch.git
cd crossfetch
python3 install.py
export PATH="$HOME/.local/bin:$PATH"
crossfetch
```

The installer copies the command and calendar module to `~/.local/bin` and the artwork and verses to `${XDG_CONFIG_HOME:-$HOME/.config}/crossfetch/assets`. Add the PATH line to your shell profile if needed. To update, run `git pull --ff-only` and `python3 install.py` in the checkout. To try it directly from the checkout, run `python3 bin/crossfetch`.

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
| `crossfetch` | Eclipse and dashboard. At widths below 88 columns, the stats occupy one column. |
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
