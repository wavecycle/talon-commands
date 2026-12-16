"""
Drives a standalone Android Emulator window (the qemu-system-* app, i.e. an
emulator that is NOT embedded in Android Studio's Running Devices panel)
through adb instead of key presses, so nothing depends on the emulator window
accepting synthetic keyboard input.

Several emulators can run at once, each as its own qemu process. The target
is picked from the focused emulator's window title, which ends in the console
port ("Android Emulator - Standard_Phone_API37:5554" -> adb serial
"emulator-5554").
"""

import os
import re
import shlex
import shutil
import subprocess
import time

from talon import Module, app, ui

mod = Module()

_TITLE_PORT = re.compile(r"Android Emulator - .*:(\d+)\s*$")

# Android KeyEvent codes (android.view.KeyEvent.KEYCODE_*).
KEYCODES = {
    "HOME": 3,
    "BACK": 4,
    "UP": 19,
    "DOWN": 20,
    "LEFT": 21,
    "RIGHT": 22,
    "VOLUME_UP": 24,
    "VOLUME_DOWN": 25,
    "POWER": 26,
    "TAB": 61,
    "SPACE": 62,
    "ENTER": 66,
    "DELETE": 67,  # backspace
    "MENU": 82,
    "ESCAPE": 111,
    "FORWARD_DELETE": 112,
    "OVERVIEW": 187,  # app switcher
}


def _adb_path() -> str | None:
    # Talon is launched from the Dock, so it doesn't inherit the shell's PATH.
    candidates = [
        os.path.expanduser("~/Library/Android/sdk/platform-tools/adb"),
        os.path.join(os.environ.get("ANDROID_HOME", ""), "platform-tools", "adb"),
        os.path.join(os.environ.get("ANDROID_SDK_ROOT", ""), "platform-tools", "adb"),
    ]
    for path in candidates:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return shutil.which("adb")


def _serial_for_app(target_app) -> str | None:
    """The adb serial of the emulator a qemu app is running, from its window title."""
    for window in target_app.windows():
        match = _TITLE_PORT.search(window.title or "")
        if match:
            return f"emulator-{match.group(1)}"
    return None


def _run(args: list[str]) -> bool:
    adb = _adb_path()
    if adb is None:
        app.notify("Android emulator", "adb not found")
        return False
    serial = _serial_for_app(ui.active_app())
    if serial is None:
        app.notify("Android emulator", "Couldn't tell which emulator is focused")
        return False
    try:
        result = subprocess.run(
            [adb, "-s", serial, *args], capture_output=True, text=True, timeout=5
        )
    except subprocess.TimeoutExpired:
        app.notify("Android emulator", f"adb timed out on {serial}")
        return False
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        app.notify("Android emulator", f"adb failed on {serial}: {detail}")
        return False
    return True


@mod.action_class
class Actions:
    def emulator_key(name: str):
        """Presses an Android key on the focused standalone emulator, by name (see KEYCODES)"""
        keycode = KEYCODES.get(name.upper())
        if keycode is None:
            app.notify("emulator_key: unknown key", name)
            return
        _run(["shell", "input", "keyevent", str(keycode)])

    def emulator_type_text(text: str):
        """Types text into the focused standalone emulator"""
        if not text:
            return
        # `input text` takes %s for a space; the rest is quoted for the
        # device-side shell, which is what actually parses the command.
        _run(["shell", "input", "text", shlex.quote(text.replace(" ", "%s"))])

    def emulator_rotate(direction: str):
        """Rotates the focused standalone emulator (LEFT or RIGHT)"""
        # The emulator console only rotates clockwise, 90 degrees a time, so
        # a left turn is three right turns.
        turns = {"RIGHT": 1, "LEFT": 3}.get(direction.upper())
        if turns is None:
            app.notify("emulator_rotate: unknown direction", direction)
            return
        for i in range(turns):
            if not _run(["emu", "rotate"]):
                return
            if i < turns - 1:
                time.sleep(0.3)
