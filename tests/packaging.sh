#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
set -eu
cd "$(dirname "$0")/.."
stage=$(mktemp -d "$PWD/.packaging-XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
home="$stage/home/tester"
app="$home/.local/lib/dino-max"
menu="$home/.local/share/applications/dino-max.desktop"
shortcut="$home/Desktop/dino-max.desktop"
rule="$stage/etc/udev/rules.d/70-dino-max.rules"
export XDG_CONFIG_HOME="$home/.config" GSETTINGS_BACKEND=keyfile
mkdir -p "$XDG_CONFIG_HOME/dino-max"
printf '[General]\nobjective=2\n' > "$XDG_CONFIG_HOME/dino-max/settings.ini"
gsettings set org.gnome.shell favorite-apps "['example.desktop']"
./install.sh --stage "$stage"
./install.sh --stage "$stage"
test "$(gsettings get org.gnome.shell favorite-apps)" = "['example.desktop', 'dino-max.desktop']"
grep -qx 'objective=2' "$XDG_CONFIG_HOME/dino-max/settings.ini"
test -s "$home/.local/share/icons/hicolor/scalable/apps/dino-max.svg"
test -s "$home/.local/share/icons/hicolor/512x512/apps/dino-max.png"
desktop-file-validate "$menu"
cmp "$shortcut" "$menu"
test -x "$shortcut"
test -x "$app/run.sh"
test -s "$app/microscope.svg"
udevadm verify "$rule"
"$app/driver/dino" test
mkdir -p "$home/Pictures/Dino Max" "$home/.config/dino-max"
touch "$home/Pictures/Dino Max/keep.png" "$home/.config/dino-max/settings.ini"
(
    cd "$app"
    HOME="$home" QT_QPA_PLATFORM=offscreen python3 -B - <<'PY'
from dino_max.__main__ import Scope, application
app = application()
window = Scope()
window.cam.timer.stop()
assert window.windowTitle() == "Dino Max"
assert not window.windowIcon().pixmap(64,64).isNull()
window.close()
PY
)
./uninstall.sh --stage "$stage"
./uninstall.sh --stage "$stage"
test "$(gsettings get org.gnome.shell favorite-apps)" = "['example.desktop']"
test ! -e "$home/.local/share/icons/hicolor/scalable/apps/dino-max.svg"
test ! -e "$home/.local/share/icons/hicolor/512x512/apps/dino-max.png"
for file in "$app" "$shortcut" "$menu" "$rule"; do test ! -e "$file"; done
test -f "$home/Pictures/Dino Max/keep.png"
test -f "$home/.config/dino-max/settings.ini"
echo 'PASS staged install, reinstall, launch components and removal'
