# SPDX-License-Identifier: GPL-3.0-only
# Shared paths for the per-user installation and isolated packaging tests.
set -eu
cd "$(dirname "$0")"
stage=
if [ "$#" -ne 0 ]; then
    if [ "$#" -ne 2 ] || [ "$1" != --stage ] || [ ! -d "$2" ]; then
        echo 'Usage: --stage /absolute/existing/test-directory' >&2; exit 2;
    fi
    case "$2" in /*) ;; *) echo "Staging path must be absolute" >&2; exit 2 ;; esac
    stage=$(realpath "$2")
    [ "$stage" != / ] || exit 2
    home="$stage/home/tester"
    desktop="$home/Desktop"
    data="$home/.local/share"
else
    [ "$(id -u)" != 0 ] || { echo 'Run as a regular user, without sudo.' >&2; exit 1; }
    home=$HOME
    data=${XDG_DATA_HOME:-"$HOME/.local/share"}
    desktop=$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")
    if [ -z "$desktop" ] || [ "$desktop" = "$HOME" ]; then desktop="$HOME/Desktop"; fi
fi
app="$home/.local/lib/dino-max"
menu="$data/applications/dino-max.desktop"
shortcut="$desktop/dino-max.desktop"
rule=70-dino-max.rules
target="$stage/etc/udev/rules.d/$rule"
system(){
    if [ -n "$stage" ]; then "$@"; else sudo "$@"; fi
}
reload(){
    if [ -z "$stage" ]; then
        sudo udevadm control --reload-rules
        sudo udevadm trigger --action=add --subsystem-match=usb --attr-match=idVendor=cdef --attr-match=idProduct=7640
        sudo udevadm settle
    fi
}
dock(){
    if [ -n "$stage" ]; then
        GSETTINGS_BACKEND=keyfile XDG_CONFIG_HOME="$home/.config" HOME="$home" \
            /usr/bin/python3 -B packaging/dock.py "$1"
    else
        /usr/bin/python3 -B packaging/dock.py "$1"
    fi
}
scalable="$data/icons/hicolor/scalable/apps"
raster="$data/icons/hicolor/512x512/apps"
