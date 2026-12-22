"""Offline smoke test with a temporary home and in-memory GNOME preferences."""
import json
import os
import subprocess
import sys
import tempfile

if __name__ == "__main__" and "--isolated" not in sys.argv:
    with tempfile.TemporaryDirectory() as home:
        subprocess.run([sys.executable, __file__, "--isolated"], check=True,
                       env={**os.environ, "HOME": home, "GSETTINGS_BACKEND": "memory",
                            "PELAGIC_TEST_HOME": home})
elif __name__ == "__main__":
    assert os.environ["PELAGIC_TEST_HOME"] == os.environ["HOME"]
    assert os.environ["GSETTINGS_BACKEND"] == "memory"
    from unittest.mock import patch
    import pelagic as app

    app.BASH.write_text("alias testprofile='pwd'\n")
    app.CODE.parent.mkdir(parents=True)
    before = {"editor.lineHeight": 20, "workbench.colorCustomizations": {"focusBorder": "#123456"}}
    app.CODE.write_text(json.dumps(before))
    shell = app.settings("org.gnome.shell")
    shell["enabled-extensions"] = [app.DING, "other"]
    old = app.snapshot()
    with patch.object(app, "install_tools"), patch.object(app, "COMMANDS", ()):
        app.install()
    assert app.DING in shell["disabled-extensions"]
    assert app.HOOK in app.BASH.read_text()
    assert app.settings("org.gnome.desktop.interface")["accent-color"] == "teal"
    user = json.loads(app.CODE.read_text())
    user["editor.tabSize"] = 2
    app.CODE.write_text(json.dumps(user))
    app.BASH.write_text(app.BASH.read_text() + "export TEST_UPDATE=1\n")
    app.restore()
    assert app.snapshot() == old
    assert app.BASH.read_text() == "alias testprofile='pwd'\nexport TEST_UPDATE=1\n"
    assert json.loads(app.CODE.read_text()) == {**before, "editor.tabSize": 2}
    assert not any(path.exists() for path in [app.DATA, app.PALETTE, app.LAUNCHER])
    print("Round trip passed")
