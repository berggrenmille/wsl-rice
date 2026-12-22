"""Install developer tools in the Pelagic tree, without changing system packages."""
import hashlib
import pathlib
import platform
import shutil
import subprocess
import tarfile
import tempfile

Path = pathlib.Path
LAZYGIT = {
    "x86_64": "a6d8b2b1e193f5a51cd69d7f33009d38842e57740a38099deb0a2865cd7c58a4",
    "arm64": "13b33efd07da18bb72728c794aafbcd5a5f6dd21ad427a235e4edf161660ccce",
}
COMMANDS = ("codex", "claude", "tmux", "lazygit", "delta", "bat", "eza", "dev")


def install_developer(stage):
    arch = platform.machine().replace("aarch64", "arm64")
    if arch not in LAZYGIT or not shutil.which("npm"):
        raise RuntimeError("Pelagic requires x86-64 or ARM64 Ubuntu and npm with Node 18+")
    tools = stage / "tools/usr/bin"
    tools.mkdir(parents=True, exist_ok=True)
    apps = stage / "developer"
    agents = stage / "agents"
    subprocess.run(["npm", "ci", "--include=optional", "--no-audit", "--no-fund"],
                   cwd=agents, check=True)
    for name in ("codex", "claude"):
        (tools / name).symlink_to(f"../../../agents/node_modules/.bin/{name}")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["apt-get", "download", "tmux", "git-delta", "bat", "eza", "libgit2-1.9"],
                       cwd=tmp, check=True)
        for package in Path(tmp).glob("*.deb"):
            subprocess.run(["dpkg-deb", "-x", package, apps], check=True)

        # Pin the upstream build so an Ubuntu Pro subscription isn't required.
        url = ("https://github.com/jesseduffield/lazygit/releases/download/"
               f"v0.68.0/lazygit_0.68.0_linux_{arch}.tar.gz")
        target = Path(tmp) / "lazygit.tar.gz"
        subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error",
                        "--retry", "2", "--output", target, url], check=True)
        if hashlib.sha256(target.read_bytes()).hexdigest() != LAZYGIT[arch]:
            raise RuntimeError("LazyGit checksum mismatch")
        with tarfile.open(target) as tar:
            for name in ("lazygit", "LICENSE"):
                (apps / name).write_bytes(tar.extractfile(name).read())
        (apps / "lazygit").chmod(0o755)
    (tools / "tmux").symlink_to("../../../developer/usr/bin/tmux")
    (tools / "lazygit").symlink_to("../../../developer/lazygit")
    (tools / "dev").symlink_to("../../../dev")
    # Keep the private libgit2 search path out of the parent shell.
    lib = next((apps / "usr/lib").glob("*/libgit2.so.1.9")).parent.name
    for name, binary in (("eza", "eza"), ("bat", "batcat"), ("delta", "delta")):
        wrapper = tools / name
        wrapper.write_text(
            '#!/bin/sh\nroot="$(dirname "$(readlink -f "$0")")/../../../developer/usr"\n'
            f'export LD_LIBRARY_PATH="$root/lib/{lib}${{LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}}"\n'
            f'exec "$root/bin/{binary}" "$@"\n')
        wrapper.chmod(0o755)
    for cmd in COMMANDS:
        flag = {"tmux": "-V", "dev": "--help"}.get(cmd, "--version")
        subprocess.run([tools / cmd, flag], stdout=subprocess.DEVNULL, check=True)
