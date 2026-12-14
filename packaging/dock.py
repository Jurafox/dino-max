# SPDX-License-Identifier: GPL-3.0-only
"""Change only the Dino Max entry in GNOME Shell favourites."""

import sys

from gi.repository import Gio

desktop_id = "dino-max.desktop"
source = Gio.SettingsSchemaSource.get_default()
schema = source.lookup("org.gnome.shell", True) if source else None
if not schema or not schema.has_key("favorite-apps"):
    print("GNOME Dock unavailable. Use the application menu.")
    sys.exit(0)
settings = Gio.Settings.new_full(schema, None, None)
key = "favorite-apps"
apps = settings.get_strv(key)
if sys.argv[1] == "install":
    if desktop_id in apps:
        sys.exit(0)
    apps.append(desktop_id)
elif sys.argv[1] == "uninstall":
    if desktop_id not in apps:
        sys.exit(0)
    apps = [app for app in apps if app != desktop_id]
else:
    sys.exit(2)
if not settings.is_writable(key) or not settings.set_strv(key, apps):
    sys.exit("GNOME favourites are locked. Use the application menu.")
Gio.Settings.sync()
