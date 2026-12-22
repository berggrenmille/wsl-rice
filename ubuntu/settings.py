"""Pelagic desktop and terminal preferences for Ubuntu GNOME."""
import configparser
import json
from pathlib import Path
from gi.repository import Gio, GioUnix

HERE = Path(__file__).resolve().parent
DATA = Path.home() / ".local/share/pelagic"
PALETTE = configparser.ConfigParser()
PALETTE.read(HERE / "Pelagic.palette")
P = PALETTE["Palette"]
ANSI = [P[f"Color{i}"] for i in range(16)]
FONT = "0xProto Nerd Font Mono"
DING = "ding@rastersoft.com"
TERM_ID = "b69fd865-8782-4c48-9b26-856b6b231cee"
PTYXIS_ID = TERM_ID.replace("-", "")


def code_settings():
    settings = json.loads((HERE / "code.json").read_text())
    colors = settings["workbench.colorCustomizations"]["[Dark Modern]"]
    colors.update({"terminal.background": P["Background"], "terminal.foreground": P["Foreground"],
                   "terminalCursor.foreground": P["Cursor"], "terminal.selectionBackground": "#194c67"})
    names = "Black Red Green Yellow Blue Magenta Cyan White".split()
    for i, value in enumerate(ANSI):
        colors["terminal.ansi" + ("Bright" if i >= 8 else "") + names[i % 8]] = value
    return settings


def favorites(pinned):
    order = ["chatgpt.desktop", "com.anthropic.Claude.desktop", "org.gnome.Terminal.desktop",
             "code_code.desktop", "firefox_firefox.desktop", "org.gnome.Nautilus.desktop"]
    available = [app for app in order if GioUnix.DesktopAppInfo.new(app)]
    stock = {"org.gnome.Yelp.desktop", "snap-store_ubuntu-software.desktop", "libreoffice-writer.desktop"}
    return available + [app for app in pinned if app not in stock and app not in available]


def preferences():
    uri = (DATA / "pelagic.png").as_uri()
    theme = "Yaru-prussiangreen-dark"
    yield "org.gnome.desktop.interface", {
        "color-scheme": "prefer-dark", "accent-color": "teal", "gtk-theme": theme,
        "icon-theme": theme,
    }
    yield "org.gnome.desktop.background", {
        "picture-uri": uri, "picture-uri-dark": uri, "picture-options": "zoom",
        "primary-color": "#030b14", "secondary-color": "#071320",
    }
    yield "org.gnome.desktop.screensaver", {"picture-uri": uri, "picture-options": "zoom"}
    shell = Gio.Settings.new("org.gnome.shell")
    pinned = shell["favorite-apps"]
    yield "org.gnome.shell", {
        "favorite-apps": favorites(pinned),
        "enabled-extensions": [e for e in shell["enabled-extensions"] if e != DING],
        "disabled-extensions": list(dict.fromkeys(shell["disabled-extensions"] + [DING])),
    }
    yield "org.gnome.shell.extensions.dash-to-dock", {
        "dock-position": "BOTTOM", "extend-height": False, "dock-fixed": False,
        "intellihide": True, "autohide": True, "dash-max-icon-size": 40,
        "show-trash": False, "show-mounts": False, "custom-background-color": True,
        "background-color": "#091827", "transparency-mode": "FIXED", "background-opacity": 0.88,
        "running-indicator-style": "DASHES", "custom-theme-customize-running-dots": True,
        "custom-theme-running-dots-color": P["Cursor"], "custom-theme-running-dots-border-width": 0,
    }
    yield "org.gnome.Terminal.Legacy.Settings", {"default-show-menubar": False}
    profiles = "org.gnome.Terminal.ProfilesList"
    ids = Gio.Settings.new(profiles)["list"]
    if TERM_ID in ids:
        raise RuntimeError("The Pelagic GNOME Terminal profile already exists")
    yield f"org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:{TERM_ID}/", {
        "scrollback-lines": 50000, "visible-name": "Pelagic", "use-system-font": False, "font": FONT + " 11",
        "use-theme-colors": False, "background-color": P["Background"],
        "foreground-color": P["Foreground"], "palette": ANSI, "cursor-shape": "ibeam",
        "cursor-colors-set": True, "cursor-background-color": P["Cursor"],
        "cursor-foreground-color": P["Background"], "highlight-colors-set": True,
        "highlight-background-color": "#194c67", "highlight-foreground-color": "#f1fbff",
        "scrollbar-policy": "never", "cell-height-scale": 1.12, "default-size-columns": 102,
        "default-size-rows": 30, "use-theme-transparency": False, "use-transparent-background": True,
        "background-transparency-percent": 5, "use-custom-command": True, "custom-command": "/bin/bash",
    }
    yield profiles, {"list": ids + [TERM_ID], "default": TERM_ID}
    ids = Gio.Settings.new("org.gnome.Ptyxis")["profile-uuids"]
    if PTYXIS_ID in ids:
        raise RuntimeError("The Pelagic Ptyxis profile already exists")
    yield f"org.gnome.Ptyxis.Profile:/org/gnome/Ptyxis/Profiles/{PTYXIS_ID}/", {
        "scrollback-lines": 50000, "label": "Pelagic", "palette": "Pelagic", "opacity": 0.95, "cell-height-scale": 1.12,
        "use-custom-command": True, "custom-command": "/bin/bash",
    }
    yield "org.gnome.Ptyxis", {
        "profile-uuids": ids + [PTYXIS_ID], "default-profile-uuid": PTYXIS_ID,
        "cursor-shape": "ibeam", "default-columns": 102, "default-rows": 30,
        "use-system-font": False, "font-name": FONT + " 11",
    }
