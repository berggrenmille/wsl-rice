#!/usr/bin/python3
"""Install or undo the Pelagic desktop as the current user."""
import argparse
import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path
from gi.repository import Gio, GLib
from settings import DATA, HERE, code_settings, preferences, DING, TERM_ID, PTYXIS_ID

HOME = Path.home()
STATE = HOME / ".local/state/pelagic"
BASH = HOME / ".bashrc"
CODE = HOME / ".config/Code/User/settings.json"
FISH = HOME / ".config/fish/conf.d/zz-pelagic.fish"
PALETTE = HOME / ".local/share/org.gnome.Ptyxis/palettes/Pelagic.palette"
HOOK = '\n# Pelagic desktop\nif [[ $- == *i* && -r "$HOME/.local/share/pelagic/interactive.bash" ]]; then\n    source "$HOME/.local/share/pelagic/interactive.bash"\nfi\n'
ASSETS = ["settings.py", "pelagic.py", "starship.toml", "interactive.bash",
          "pelagic.fish", "Pelagic.palette", "code.json", "pelagic.png"]


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        f.write(text)
    if path.exists():
        shutil.copymode(path, f.name)
    os.replace(f.name, path)


def encode(value):
    return json.dumps(value, indent=4, ensure_ascii=False) + "\n"


def settings(spec):
    if ":" in spec:
        return Gio.Settings.new_with_path(*spec.split(":", 1))
    return Gio.Settings.new(spec)


def snapshot():
    changes = []
    for spec, entries in preferences():
        group = settings(spec)
        for key, new in entries.items():
            value = GLib.Variant(group.get_value(key).get_type_string(), new)
            schema = group.props.settings_schema.get_key(key)
            if not group.is_writable(key) or not schema.range_check(value):
                raise RuntimeError(f"Unsupported preference {spec} {key}")
            old = group.get_user_value(key)
            changes.append([spec, key, old.unpack() if old is not None else None, new])
    return changes


def configure(changes, undo=False):
    for spec, key, old, new in (reversed(changes) if undo else changes):
        group = settings(spec)
        target = old if undo else new
        if undo and group[key] != new:
            # Preserve other extensions and profiles added after installation.
            if key in ("disabled-extensions", "enabled-extensions", "profile-uuids", "list"):
                owned = {DING, TERM_ID, PTYXIS_ID}
                original = old if old is not None else group.get_default_value(key).unpack()
                target = [x for x in group[key] if x not in owned]
                target += [x for x in original if x in owned]
            else:
                print(f"Keeping newer preference {key}")
                continue
        if target is None:
            group.reset(key)
        else:
            group[key] = target
    Gio.Settings.sync()


def merge(current, patch, original=None):
    """On undo, restore only leaf settings whose installed values are unchanged."""
    for key, value in patch.items():
        if isinstance(value, dict):
            if original is not None and not isinstance(current.get(key), dict):
                continue
            before = None if original is None else original.get(key, {})
            merge(current.setdefault(key, {}), value, before)
            if original is not None and not current[key] and key not in original:
                del current[key]
        elif original is None:
            current[key] = value
        elif current.get(key) == value:
            if key in original:
                current[key] = original[key]
            else:
                del current[key]


def install_tools(stage):
    # APT verifies these archives against the machine's configured package indexes.
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["apt-get", "download", "fzf", "fd-find", "ripgrep", "zoxide", "ble.sh"],
                       cwd=tmp, check=True)
        for archive in Path(tmp).glob("*.deb"):
            subprocess.run(["dpkg-deb", "-x", archive, stage / "tools"], check=True)
    bin_dir = stage / "tools/usr/bin"
    (bin_dir / "fd").symlink_to("fdfind")
    for exe in ("fzf", "fd", "rg", "zoxide"):
        subprocess.run([bin_dir / exe, "--version"], check=True)
    for name in ("blesh/ble.sh", "bash-completion/completions/rg", "bash-completion/completions/fd.bash"):
        if not (stage / "tools/usr/share" / name).is_file():
            raise RuntimeError(f"Ubuntu package missing {name}")


def install():
    if os.getuid() == 0:
        raise SystemExit("Run in your desktop session without sudo")
    for path in (STATE, DATA, FISH, PALETTE):
        if path.exists() or path.is_symlink():
            raise SystemExit(f"Already present: {path}. Restore Pelagic before reinstalling.")
    if BASH.is_symlink() or CODE.is_symlink():
        raise SystemExit("Refusing to replace linked shell or editor settings")
    changes = snapshot()
    bashrc = BASH.read_text() if BASH.exists() else ""
    if HOOK in bashrc:
        raise SystemExit("Pelagic already loaded in .bashrc")
    editor = None
    if CODE.exists():
        editor = json.loads(CODE.read_text())
        merge(editor, code_settings())
    DATA.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DATA.parent) as tmp:
        stage = Path(tmp) / "pelagic"
        stage.mkdir()
        for asset in ASSETS:
            shutil.copy2(HERE / asset, stage / asset)
        install_tools(stage)
        STATE.mkdir(parents=True, mode=0o700)
        for path in (BASH, CODE):
            if path.exists():
                shutil.copy2(path, STATE / path.name)
        write(STATE / "desktop.json", encode(changes))
        stage.rename(DATA)
    try:
        write(FISH, (DATA / "pelagic.fish").read_text())
        write(PALETTE, (DATA / "Pelagic.palette").read_text())
        write(BASH, bashrc + HOOK)
        if editor is not None:
            write(CODE, encode(editor))
        configure(changes)
        verify()
    except BaseException:
        restore()
        raise
    print(f"Pelagic installed. Original settings are in {STATE}")


def verify():
    bad = []
    for spec, key, _, new in json.loads((STATE / "desktop.json").read_text()):
        if settings(spec)[key] != new:
            bad.append(f"{spec} {key}")
    for path in [DATA / name for name in ASSETS] + [PALETTE, FISH]:
        if not path.is_file():
            bad.append(str(path))
    if HOOK not in BASH.read_text():
        bad.append("Bash loader")
    if (STATE / CODE.name).exists():
        current = json.loads(CODE.read_text())
        expected = json.loads(CODE.read_text())
        merge(expected, code_settings())
        if current != expected:
            bad.append("Code preferences")
    if bad:
        raise SystemExit("Differences found: " + ", ".join(bad))
    print("Desktop, terminal, shell and editor settings verified.")


def restore():
    if not (STATE / "desktop.json").exists() or not (DATA / "pelagic.py").is_file():
        raise SystemExit("No active Pelagic install found")
    configure(json.loads((STATE / "desktop.json").read_text()), undo=True)
    if BASH.exists():
        cleaned = BASH.read_text().replace(HOOK, "")
        if cleaned or (STATE / BASH.name).exists():
            write(BASH, cleaned)
        else:
            BASH.unlink()
    if (STATE / CODE.name).exists() and CODE.exists():
        original = (STATE / CODE.name).read_text()
        current = json.loads(CODE.read_text())
        merge(current, code_settings(), json.loads(original))
        write(CODE, original if current == json.loads(original) else encode(current))
    for path, name in [(FISH, "pelagic.fish"), (PALETTE, "Pelagic.palette")]:
        if path.exists() and path.read_bytes() == (DATA / name).read_bytes():
            path.unlink()
    # Keep a reversible archive, including any local changes to the theme.
    archive = Path(tempfile.mkdtemp(prefix="pelagic-restored-", dir=STATE.parent))
    STATE.rename(archive / "before")
    DATA.rename(archive / "theme")
    print(f"Restored. Open a new terminal. Archive: {archive}")


def info():
    hours, seconds = divmod(int(float(Path("/proc/uptime").read_text().split()[0])), 3600)
    mem = {p[0]: int(p[1]) for p in (line.split() for line in Path("/proc/meminfo").read_text().splitlines())}
    used = (mem["MemTotal:"] - mem["MemAvailable:"]) / 2**20
    disk = shutil.disk_usage(HOME)
    rows = [
        ("system", platform.freedesktop_os_release()["PRETTY_NAME"]),
        ("kernel", platform.release()), ("uptime", f"{hours}h {seconds // 60:02}m"),
        ("memory", f"{used:.1f} / {mem['MemTotal:'] / 2**20:.1f} GiB"),
        ("home", f"{disk.free / 2**30:.0f} GiB free"),
    ]
    battery = next(Path("/sys/class/power_supply").glob("BAT*/capacity"), None)
    if battery:
        rows.append(("battery", battery.read_text().strip() + "%"))
    teal, blue, dim, reset = ("\033[38;2;80;227;211m", "\033[38;2;149;206;255m",
                              "\033[38;2;130;158;181m", "\033[0m")
    if not os.isatty(1) or "NO_COLOR" in os.environ:
        teal = blue = dim = reset = ""
    print(f"\n  {teal}◒  pelagic{reset}\n")
    for label, value in rows:
        print(f"  {dim}{label:<10}{blue}{value}{reset}")
    print()


if __name__ == "__main__":
    commands = {"install": install, "verify": verify, "restore": restore, "info": info}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", choices=commands, default="info")
    commands[parser.parse_args().command]()
