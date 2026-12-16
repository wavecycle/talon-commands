# Standalone Android Emulator windows — an emulator running in its own
# window rather than embedded in Android Studio's Running Devices panel.
# macOS reports those as the app "qemu-system-aarch64" (or -x86_64).
#
# Everything except scrolling goes through adb (see android_emulator_adb.py),
# aimed at whichever emulator window is focused. For the embedded case see
# androidstudio.talon and native_hid_droid.talon.

os: mac
app.name: /^qemu-system/
-

(emulator|robot) home: user.emulator_key("HOME")
(emulator|robot|go) back: user.emulator_key("BACK")
(emulator|robot) overview: user.emulator_key("OVERVIEW")
(emulator|robot) menu: user.emulator_key("MENU")
(emulator|robot) power: user.emulator_key("POWER")
(emulator|robot) volume up: user.emulator_key("VOLUME_UP")
(emulator|robot) volume down: user.emulator_key("VOLUME_DOWN")

[robot] rotate left: user.emulator_rotate("LEFT")
[robot] rotate right: user.emulator_rotate("RIGHT")

robot type <user.text>: user.emulator_type_text(user.text)

robot enter: user.emulator_key("ENTER")
robot delete: user.emulator_key("DELETE")
robot forward delete: user.emulator_key("FORWARD_DELETE")
robot tab: user.emulator_key("TAB")
robot space: user.emulator_key("SPACE")
robot escape: user.emulator_key("ESCAPE")

# Arrow keys. "robot up/down" are taken by scrolling below, matching the
# embedded emulator, so the arrows are "go ..." only.
go up: user.emulator_key("UP")
go down: user.emulator_key("DOWN")
go left: user.emulator_key("LEFT")
go right: user.emulator_key("RIGHT")

# Scrolling drags from wherever the mouse pointer is, so keep the pointer
# over the middle of the emulator screen. The number is the drag distance in
# points.
robot up: user.hid_drag_scroll("UP", 300)
robot down: user.hid_drag_scroll("DOWN", 300)
