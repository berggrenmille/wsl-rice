"""A small, offline terminal greeting. Two square pixels per character cell."""
import os
import platform
import shutil
import sys
from pathlib import Path

TEAL, SKY, TEXT, MUTED = "50e3d3", "95ceff", "d4e6f4", "829eb5"
OCEAN = ("102442", "153767", "185295", "146dbc", "188dd5", "23b6d2",
         "32daca", "82f4ea", "cefaff")
RESET = "\033[0m"


def ink(rgb, background=False):
    if not rgb:
        return "\033[49m" if background else "\033[39m"
    r, g, b = bytes.fromhex(rgb)
    return f"\033[{48 if background else 38};2;{r};{g};{b}m"


def planet():
    # Draw the far side of the rings behind the planet and the near side in front.
    grid = [[None] * 34 for _ in range(22)]
    for j, row in enumerate(grid):
        for i in range(len(row)):
            x, y = i - 16.5, (j - 10.5) * 1.09
            u, v = 0.94*x - 0.342*y, 0.342*x + 0.94*y
            radius = (x*x + y*y)**0.5
            ring = (u*u + (v * 3.9)**2)**0.5
            if radius <= 9.5:
                light = (-0.68*x - 0.84*y) / 9.5
                stripe = (0, 0, 1, 0, -1, 0, 0, 1, 0)[int(v + 11 + u*u/70) % 9]
                level = int(3.2 + 3.7*light) + stripe
                if radius > 8.6:
                    level += 2
                if 2 < v < 4:
                    level -= 2
                row[i] = OCEAN[max(0, min(8, level))]
            if (radius > 9.5 or v > 0) and 11.6 < ring < 17.4:
                edge = ring > 16
                row[i] = OCEAN[(6 if edge else 8) if v > 0 else (3 if edge else 4)]
                if 14.2 < ring < 16:
                    row[i] = OCEAN[5 if v > 0 else 2]
    for x, y in ((5, 5), (28, 16)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            grid[y+dy][x+dx] = OCEAN[5]
        grid[y][x] = OCEAN[8]
    for x, y in ((1, 9), (10, 1), (25, 2), (32, 12), (22, 20), (8, 19)):
        grid[y][x] = SKY
    for top, bottom in zip(grid[::2], grid[1::2]):
        line = []
        for a, b in zip(top, bottom):
            if a or b:
                line.append(ink(a or b) + ink(b if a else None, True) + ("▀" if a else "▄") + RESET)
            else:
                line.append(" ")
        yield "".join(line)


def info(shell=None):
    cols, height = shutil.get_terminal_size()
    color = sys.stdout.isatty() and "NO_COLOR" not in os.environ and os.getenv("TERM") != "dumb"
    os_name = platform.freedesktop_os_release()["PRETTY_NAME"]
    hours, seconds = divmod(int(float(Path("/proc/uptime").read_text().split()[0])), 3600)
    uptime = f"{hours}h {seconds // 60:02}m"
    if sys.stdout.isatty() and (cols < 42 or height < 14):
        line = f"pelagic  ·  {os_name}  ·  {uptime}"
        print((ink(TEAL) if color else "") + line[:cols-1] + (RESET if color else ""))
        return
    mem = {p[0]: int(p[1]) for p in (line.split() for line in Path("/proc/meminfo").read_text().splitlines())}
    used = (mem["MemTotal:"] - mem["MemAvailable:"]) / 2**20
    disk = shutil.disk_usage(Path.home())
    shell = shell or Path(os.environ.get("SHELL", "bash")).name
    rows = [
        ("system", os_name), ("kernel", platform.release()), ("shell", shell),
        ("uptime", uptime), ("memory", f"{used:.1f} / {mem['MemTotal:'] / 2**20:.1f} GiB"),
        ("home", f"{disk.free / 2**30:.0f} GiB free"),
    ]
    battery = next(Path("/sys/class/power_supply").glob("BAT*/capacity"), None)
    if battery:
        rows.append(("battery", battery.read_text().strip() + "%"))

    def paint(rgb, value):
        return ink(rgb) + value + RESET if color else value

    wide = color and cols >= 76
    width = max(1, cols - (52 if wide else 14))
    lines = [paint(TEAL, "P E L A G I C"), ""]
    lines += [paint(MUTED, f"{key:<10}") + paint(TEXT, value[:width]) for key, value in rows]
    lines += ["", "".join(paint(c, "━━━") for c in OCEAN[1:8])] if color else []
    art = list(planet()) if wide else []
    print()
    for i, line in enumerate(lines):
        print("  " + (art[i] + "    " if wide else "") + line)
    print()


if __name__ == "__main__":
    try:
        info(sys.argv[1] if len(sys.argv) > 1 else None)
    except (OSError, KeyError, ValueError):
        # A transient device or procfs read failure should never slow shell startup.
        pass
