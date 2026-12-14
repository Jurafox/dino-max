#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
set -eu
. "$(dirname "$0")/packaging/paths.sh"
if [ -e "$target" ]; then
    if cmp -s "packaging/$rule" "$target"; then
        system rm -- "$target"
        reload
    else
        echo "Preserving modified rule $target" >&2
    fi
fi
for file in "$menu" "$shortcut"; do
    if [ -f "$file" ] && grep -qx 'X-Dino-Max-Managed=true' "$file"; then
        rm -- "$file"
    fi
done
if [ -f "$app/.dino-max-install" ]; then
    dock uninstall
    rm -f -- "$scalable/dino-max.svg" "$raster/dino-max.png"
    rm -f -- "$app/.dino-max-install" "$app/driver/dino" "$app/run.sh" "$app/VERSION" "$app/microscope.svg" "$app/LICENSE" "$app/README.md" "$app/dino-max.desktop" "$app/licenses/GPL-2" "$app/licenses/GPL-3"
    rm -f -- "$app/AUTHORS.md" "$app/CONTRIBUTORS.md" "$app/THIRD_PARTY_NOTICES.md" "$app/CHANGELOG.md"
    for name in __main__.py color.py view.py device.py media.py style.qss; do
        rm -f -- "$app/dino_max/$name"
    done
    rmdir --ignore-fail-on-non-empty "$app/driver" "$app/dino_max" "$app/licenses" "$app"
fi
echo 'Dino Max removed. Settings, captures and shared distribution packages were retained.'
