# Pelagic

A dark desktop for native Ubuntu 26.04 on GNOME 50. The ocean planet sits on the right, leaving a quiet patch of sky on the left for a terminal.

![Pelagic wallpaper](pelagic.png)

## Pelagic Studio

Press **Super** and search for **Pelagic Studio** to open a maximized project picker. From Bash, use `dev` for the same picker, `dev .` for the current repo or `dev ~/Projects/my-app` for a specific checkout. The picker searches common project directories, the current folder and previously opened repos. Use an explicit path for projects elsewhere. Both `~/Repos` and `~/repos` are searched.

Worktrees require a Git checkout with at least one commit. A downloaded source archive may include `.gitignore` without any history. Clone the original repository into a separate directory and compare your local changes before moving them over. Running `dev` never initializes a repository or creates a first commit.

| Pane | Location | Purpose |
| --- | --- | --- |
| 1 · Codex · cyan | `pelagic/codex` | Give Codex a task |
| 2 · Claude · amber | `pelagic/claude` | Give Claude a separate task |
| 3 · Bash · blue | Original checkout | Run tests, review changes and integrate work |

Both CLIs start interactively with their normal sign-in, trust and approval prompts. Opening a workspace does not send a task. On first use, complete sign-in in the appropriate pane if prompted. See [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) and [Claude Code setup](https://code.claude.com/docs/en/setup).

### Workspace shortcuts

Press **Ctrl+B**, release, then press the listed key. The mouse also selects and resizes panes.

| Key | Action |
| --- | --- |
| 1 / 2 / 3 | Focus Codex, Claude or Bash. Alt+1 through Alt+3 also work if the terminal passes them through |
| z | Zoom the focused pane or return to the split view |
| r | Review both branches, recent commits and local edits |
| g | Open LazyGit in the focused pane's working directory |
| d | Detach and leave the session running |

Reopen the same project with `dev` to reattach. After a reboot, the directories and branches persist and the CLIs start fresh. Exiting an agent leaves Bash in that worktree. Type `codex` or `claude` to restart it. The dedicated tmux server is named `pelagic` and uses its own configuration.

### Worktrees and review

On first launch the two linked worktrees start from the main checkout's current commit. Uncommitted files, ignored secrets and installed dependencies stay in the original directory. Set up dependencies in each worktree as needed. The checkout directories are separate, but Git refs and local machine resources are shared. Worktrees are not a security sandbox.

Each repo has one reusable pair under `~/.local/share/pelagic-worktrees/`. Existing work is never reset on launch. Later changes on the original branch do not automatically update the agent branches. The launcher stops if a branch name is already in use before setup, or if an agent checkout is on the wrong branch.

| Command | Action |
| --- | --- |
| `dev --list` | List discovered repositories |
| `dev --prepare .` | Create or validate the worktrees without opening agents |
| `dev --detach .` | Start the workspace in the background |
| `dev --status` | Show paths and compare both agents with the starting commit |
| `git worktree list` | Locate each checkout |
| `git diff HEAD...pelagic/codex` | Review committed Codex changes from the original checkout |
| `git diff HEAD...pelagic/claude` | Review committed Claude changes from the original checkout |

Use the review popup or LazyGit to inspect uncommitted changes. The launcher never merges, pushes or deletes branches.

## Everyday use

New interactive Bash terminals greet you with a pixel-art planet and live system stats. The art appears at 76 columns or wider with at least 14 rows and color enabled. Smaller terminals use a compact summary. Run `pelagic` to see it again.

Press **Super+D** to reveal the desktop. The bottom dock moves away when a window overlaps it. Desktop icons are hidden. **Super+E** opens Files, where the Desktop folder still holds the same files.

Super+1 through Super+6 target ChatGPT, Claude, Terminal, VS Code, Firefox and Files in that order when all are installed. GNOME Terminal, Ptyxis, tmux and VS Code use 50,000 lines of scrollback. New GNOME Terminal and Ptyxis windows start Bash. The installer leaves account login shells unchanged. In VS Code, open a fresh integrated terminal to use **Bash (Pelagic)**.

| Key or command | Action |
| --- | --- |
| Ctrl+R | Search Bash history with fzf |
| Ctrl+T | Insert a file path |
| Alt+C | Choose a directory |
| Right arrow | Accept a suggestion at the end of the line |
| `z project` | Jump to a directory visited earlier |
| `zi` | Choose from visited directories |
| `lg` | Review the current repo in LazyGit |
| `ll` or `tree` | List files with Git information or a two-level eza tree |
| `bat README.md` | Read a file with syntax highlighting |
| `git diff` | Review changes through delta in an interactive terminal |
| `fd README` | Find matching filenames |
| `rg -n TODO` | Search file contents with line numbers |
| `pelagic` | Show uptime, memory, disk space and battery |
| `pelagic verify` | Check the active preferences against the installation |
| `pelagic restore` | Restore previous preferences, then open a fresh terminal |

## Install

Designed for an Ubuntu 26.04 GNOME session with Ubuntu Dock, Yaru, GNOME Terminal, Ptyxis, Bash, Git, curl, Python 3, PyGObject, Node.js 18+ and npm on x86-64 or ARM64. The prompt uses an existing Starship installation and 0xProto Nerd Font Mono. The installer expects stock home directory locations and an up-to-date APT index. Run as your desktop user from the repository root.

```bash
python3 ubuntu/pelagic.py install
```

The installer extracts Ubuntu packages for ble.sh, fzf, fd-find, ripgrep, zoxide, tmux, bat, eza, delta and libgit2 under `~/.local/share/pelagic`. It verifies the pinned upstream LazyGit release and runs `npm ci` with the included lockfile for both agents. No administrator privileges are required. The local copies are outside system package upgrades. To refresh pinned versions, update the package lock or release checksums before restoring and reinstalling. Starship, fnm and pnpm are picked up if already present. The installer appends a loader to `.bashrc` that runs only in interactive Bash sessions.

The desktop uses dark Yaru with a teal accent, a 40 px dock and the [original wallpaper](artwork.md). The installer unpins Help, App Center and Writer from the default dock, hides mount and trash icons there, and disables Desktop Icons NG. The applications remain installed. Both terminals get separate profiles with the same 16 colors. The editor uses Dark Modern with scoped color overrides. The installer updates an existing VS Code settings file only if it is plain JSON. Linked settings files and JSON with comments require manual integration.

## Tests

Run `python3 test_install.py` from the directory containing this guide for an offline settings round trip. With the tools installed, run `python3 test_dev.py` for a temporary repo, isolated tmux server and stand-in agents. It checks pane layout, separate branches, local edits, reattachment and review commands.

## Undo

Finish work and exit active studio sessions before restoring. Worktrees and branches live outside the theme and remain available after restore.

Original preferences, Bash and VS Code backups live in the private directory `~/.local/state/pelagic`. The installed copy is independent of the checkout. If the shell function is unavailable, run this from any shell.

```bash
/usr/bin/python3 ~/.local/share/pelagic/pelagic.py restore
```

Restore removes the loader, keeps later edits to unrelated preferences, and moves the previous theme and backups into a unique `~/.local/state/pelagic-restored-*` directory. Start a new terminal afterward. History, zoxide's database and tool caches stay in your account.

## Design references

The configuration uses [Ubuntu's desktop components](https://help.ubuntu.com/stable/ubuntu-help/gnome-on-ubuntu.html.en), [GNOME Terminal profiles](https://help.gnome.org/gnome-terminal/pref-profiles.html), [Starship](https://starship.rs/config/), [ble.sh](https://github.com/akinomyoga/ble.sh), [fzf](https://github.com/junegunn/fzf) and [VS Code theme overrides](https://code.visualstudio.com/docs/configure/themes). The native installer does not read or import the WSL setup.
