# Pelagic

A dark desktop for native Ubuntu 26.04 on GNOME 50. The ocean planet sits on the right, leaving a quiet patch of sky on the left for a terminal.

![Pelagic wallpaper](pelagic.png)

## Everyday use

New interactive Bash and Fish terminals greet you with a pixel-art planet and live system stats. The art appears at 76 columns or wider with at least 14 rows and color enabled. Smaller terminals use a compact summary. Run `pelagic` to see it again.

Press **Super+D** to reveal the desktop. The bottom dock moves away when a window overlaps it. Desktop icons are hidden. **Super+E** opens Files, where the Desktop folder still holds the same files.

New GNOME Terminal and Ptyxis windows start Bash. The account login shell stays unchanged. Type `fish` for a Fish session and `exit` to return. In VS Code, open a fresh integrated terminal to use **Bash (Pelagic)**.

| Key or command | Action |
| --- | --- |
| Ctrl+R | Search Bash history with fzf |
| Ctrl+T | Insert a file path |
| Alt+C | Choose a directory |
| Right arrow | Accept a suggestion at the end of the line |
| `z project` | Jump to a directory visited earlier |
| `zi` | Choose from visited directories |
| `fd README` | Find matching filenames |
| `rg -n TODO` | Search file contents with line numbers |
| `pelagic` | Show uptime, memory, disk space and battery |
| `pelagic verify` | Check the active preferences against the installation |
| `pelagic restore` | Restore previous preferences, then open a fresh terminal |

## Install

Designed for an Ubuntu 26.04 GNOME session with Ubuntu Dock, Yaru, GNOME Terminal, Ptyxis, Bash, Python 3 and PyGObject. The prompt uses an existing Starship installation and 0xProto Nerd Font Mono. The installer expects stock home directory locations and an up-to-date APT index. Run as your desktop user from the repository root.

```bash
python3 ubuntu/pelagic.py install
```

The installer uses APT to download ble.sh, fzf, fd-find, ripgrep and zoxide. It extracts the packages under `~/.local/share/pelagic/tools` for interactive Bash. The local copies are outside normal package upgrades. Restore and reinstall to refresh them. Starship, fnm and pnpm are picked up if already present. Existing shell files stay in place, with a guarded loader appended to `.bashrc` and an interactive Fish snippet in `conf.d`.

The desktop uses dark Yaru with a teal accent, a 40 px dock and the [original wallpaper](artwork.md). The installer unpins Help, App Center and Writer from the default dock, hides mount and trash icons there, and disables Desktop Icons NG. The applications remain installed. Both terminals get separate profiles with the same 16 colors. The editor uses Dark Modern with scoped color overrides. The installer updates an existing VS Code settings file only if it is plain JSON. Linked settings files and JSON with comments require manual integration.

## Undo

Original preferences, Bash and VS Code backups live in the private directory `~/.local/state/pelagic`. The installed copy is independent of the checkout. If the shell function is unavailable, run this from any shell.

```bash
/usr/bin/python3 ~/.local/share/pelagic/pelagic.py restore
```

Restore removes the loader, keeps later edits to unrelated preferences, and moves the previous theme and backups into a unique `~/.local/state/pelagic-restored-*` directory. Start a new terminal afterward. History, zoxide's database and tool caches stay in your account.

## Design references

The configuration uses [Ubuntu's desktop components](https://help.ubuntu.com/stable/ubuntu-help/gnome-on-ubuntu.html.en), [GNOME Terminal profiles](https://help.gnome.org/gnome-terminal/pref-profiles.html), [Starship](https://starship.rs/config/), [ble.sh](https://github.com/akinomyoga/ble.sh), [fzf](https://github.com/junegunn/fzf) and [VS Code theme overrides](https://code.visualstudio.com/docs/configure/themes). The native installer does not read or import the WSL setup.
