# Crossfetch

![Gruvpine theme](docs/badges/theme.svg) ![Python 3.9+](docs/badges/python.svg) [![MIT license](docs/badges/license.svg)](LICENSE)

A solar eclipse glows beside your system stats when you open a terminal. The corona moves for one second, a bead of sunlight travels around the rim, and the dashboard settles into your scrollback. Crossfetch draws the art and collects the stats using Python’s standard library.

![Crossfetch running on macOS with the full Gruvpine eclipse and system dashboard](docs/screenshots/dashboard.png)

## Install

On macOS, Linux or WSL, run the following with Python 3.9 or later.

```sh
git clone https://gitlab.com/DAEMON-404/crossfetch.git
cd crossfetch
python3 install.py
export PATH="$HOME/.local/bin:$PATH"
crossfetch
```

The installer copies the command to `~/.local/bin` and the animation to `${XDG_CONFIG_HOME:-$HOME/.config}/crossfetch/assets`. Add the PATH line to your shell profile if needed. To update, run `git pull --ff-only` and `python3 install.py` in the checkout. To try it directly from the checkout, run `python3 bin/crossfetch`.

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
| `crossfetch --logo --loops 0` | The eclipse on its own. Press a key to end the animation. |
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

The 37 × 19-cell artwork uses precomputed true-colour half blocks. Only the logo column redraws during playback. A Nerd Font supplies the small dashboard icons.
