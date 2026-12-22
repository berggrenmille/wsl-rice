"""Integration test using Git, a private tmux socket and harmless stand-in CLIs."""
import os
from pathlib import Path
import subprocess as sp
import tempfile
import time

HERE = Path(__file__).resolve().parent


def test():
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        repo = home / "Repos/Floating rock's orbit"
        repo.mkdir(parents=True)
        for name in ("codex", "claude"):
            stub = home / name
            stub.write_text('#!/bin/sh\necho "ready: $(basename "$0")"\nexec sleep 75\n')
            stub.chmod(0o755)
        env = dict(os.environ, HOME=tmp, TMUX_TMPDIR=tmp, TERM="xterm-256color",
                   PATH=f"{home}:{os.environ['PATH']}", SHELL="/bin/bash")
        for key in ("TMUX", "TMUX_PANE", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            env.pop(key, None)

        def run(*cmd, cwd=repo):
            return sp.check_output(cmd, cwd=cwd, env=env, text=True, timeout=12).strip()

        def dev(*args, cwd=repo):
            return run(HERE / "dev", *args, cwd=cwd)

        def tm(*args):
            return run("tmux", "-L", "pelagic", *args)

        def check_error(folder, expected):
            result = sp.run([HERE / "dev", "--prepare", folder], env=env, cwd=home,
                            text=True, capture_output=True, timeout=12)
            assert result.returncode and expected in result.stderr, result.stderr
            assert "PosixPath" not in result.stderr and "Traceback" not in result.stderr

        check_error(home / "missing", "directory not found")
        check_error(repo, "not a Git checkout")
        assert not (repo / ".git").exists()
        run("git", "init", "-q", "-b", "main")
        check_error(repo, "first commit")
        (repo / "sky.txt").write_text("committed")
        run("git", "add", "sky.txt")
        run("git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "base")
        (repo / "sky.txt").write_text("original local changes")
        assert str(repo) in dev("--list", cwd=home)
        try:
            dev("--detach", str(repo), cwd=home)
            time.sleep(.5)
            rows = tm("list-panes", "-F", "#{pane_index}|#{pane_current_path}|#{@role}|#{history_limit}")
            print(rows)
            panes = [line.split("|") for line in rows.splitlines()]
            assert len(panes) == 3 and all(p[3] == "50000" for p in panes)
            assert [p[2] for p in panes] == ["1  CODEX", "2  CLAUDE", "3  BASH"]
            assert panes[2][1] == str(repo)
            a, b = [Path(p[1]) for p in panes[:2]]
            assert a != b and repo not in (a, b)
            for i, folder in enumerate((a, b)):
                label = ("codex", "claude")[i]
                assert "ready: " + label in tm("capture-pane", "-p", "-t", str(i))
                assert run("git", "branch", "--show-current", cwd=folder) == "pelagic/" + label
                assert (folder / "sky.txt").read_text() == "committed"
            (a / "sky.txt").write_text("work in progress")
            assert (b / "sky.txt").read_text() == "committed"
            (b / "pending.txt").write_text("claude")
            session = tm("list-sessions", "-F", "#{session_id}")
            dev("--detach", ".", cwd=a)
            assert tm("list-sessions", "-F", "#{session_id}") == session
            assert tm("list-panes", "-F", "#{pane_index}|#{pane_current_path}|#{@role}|#{history_limit}") == rows
            assert "pending.txt" in dev("--status", cwd=b)
            assert "sky.txt" in dev("--status", cwd=repo)
            assert (repo / "sky.txt").read_text() == "original local changes"
            assert (a / "sky.txt").read_text() == "work in progress"
            assert run("git", "branch", "--show-current") == "main"
            assert "display-popup" in tm("list-keys", "-T", "prefix", "g")
            assert "display-popup" in tm("list-keys", "-T", "prefix", "r")
            print("Isolated branches, pane layout, status, dirty files and reattachment passed.")
        finally:
            sp.run(["tmux", "-L", "pelagic", "kill-server"], env=env, stderr=sp.DEVNULL)


if __name__ == "__main__":
    test()
