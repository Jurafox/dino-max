#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
set -eu
. "$(dirname "$0")/packaging/paths.sh"
if [ -z "$stage" ]; then
    sudo apt-get update
    sudo apt-get install -y --no-install-recommends gcc libc6-dev pkg-config libusb-1.0-0-dev python3 python3-gi gir1.2-glib-2.0 python3-numpy python3-opencv python3-pyqt6 python3-pyqt6.qtsvg libqt6svg6 qt6-qpa-plugins qt6-wayland desktop-file-utils xdg-user-dirs udev
    desktop=$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")
    if [ -z "$desktop" ] || [ "$desktop" = "$HOME" ]; then desktop="$HOME/Desktop"; fi
    shortcut="$desktop/dino-max.desktop"
fi
if [ -L "$target" ] || { [ -e "$target" ] && ! cmp -s "packaging/$rule" "$target"; }; then
    echo "Refusing to replace a different rule at $target" >&2; exit 1
fi
if [ -e "$app" ] && [ ! -f "$app/.dino-max-install" ]; then
    echo "Unmanaged directory: $app" >&2; exit 1
fi
if [ ! -f "$app/.dino-max-install" ]; then
    for icon in "$scalable/dino-max.svg" "$raster/dino-max.png"; do
        if [ -e "$icon" ]; then echo "Unmanaged icon: $icon" >&2; exit 1; fi
    done
fi
for file in "$menu" "$shortcut"; do
    if [ -e "$file" ] && ! grep -qx 'X-Dino-Max-Managed=true' "$file"; then
        echo "Unmanaged launcher: $file" >&2; exit 1
    fi
done
(cd driver && sh build)
mkdir -p "$scalable" "$raster" "$app/driver" "$app/dino_max" "$app/licenses" "$(dirname "$menu")" "$desktop"
touch "$app/.dino-max-install"
install -m 755 driver/dino "$app/driver/"
install -m 755 run.sh "$app/"
install -m 644 VERSION microscope.svg LICENSE README.md AUTHORS.md CONTRIBUTORS.md THIRD_PARTY_NOTICES.md CHANGELOG.md "$app/"
install -m 644 microscope.svg "$scalable/dino-max.svg"
install -m 644 microscope.png "$raster/dino-max.png"
install -m 644 licenses/GPL-* "$app/licenses/"
install -m 644 dino_max/__main__.py dino_max/color.py dino_max/view.py dino_max/device.py dino_max/media.py dino_max/style.qss "$app/dino_max/"
cat > "$app/dino-max.desktop" <<ENTRY
[Desktop Entry]
Type=Application
Name=Dino Max
Comment=USB microscope imaging and measurement
Exec="$app/run.sh"
Icon=dino-max
Terminal=false
Categories=Graphics;Photography;
StartupWMClass=Dino Max
X-Dino-Max-Managed=true
ENTRY
desktop-file-validate "$app/dino-max.desktop"
install -m 644 "$app/dino-max.desktop" "$menu"
install -m 755 "$app/dino-max.desktop" "$shortcut"
system install -D -m 644 "packaging/$rule" "$target"
reload
dock install
echo "Dino Max installed at $app. Reconnect the microscope if needed."
