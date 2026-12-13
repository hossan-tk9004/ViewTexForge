"""Remember the user's last edits in Blender's user configuration directory."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import bpy
from bpy.app.handlers import persistent


_saved_properties = set()
_restoring = False


def _settings_path():
    config = bpy.utils.user_resource('CONFIG')
    return Path(config) / "viewtexforge-settings.sqlite3" if config else None


def remember(name, update=None):
    _saved_properties.add(name)

    def on_update(settings, context):
        if update is not None:
            update(settings, context)
        if _restoring:
            return

        path = _settings_path()
        if path is None:
            return
        value = getattr(settings, name)
        if not isinstance(value, (bool, int, float, str)):
            value = list(value)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT)")
                db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, json.dumps(value)))
        except (OSError, sqlite3.Error):
            print("[ViewTexForge] Could not save local settings.")

    return on_update


@persistent
def restore_settings(_=None):
    global _restoring
    path = _settings_path()
    if path is None or not path.is_file():
        return
    try:
        with closing(sqlite3.connect(path)) as db:
            values = db.execute("SELECT name, value FROM settings ORDER BY name").fetchall()
    except sqlite3.Error:
        print("[ViewTexForge] Could not read local settings.")
        return

    _restoring = True
    try:
        for scene in bpy.data.scenes:
            settings = scene.viewtexforge_settings
            for name, value in values:
                if name not in _saved_properties or settings.is_property_set(name):
                    continue
                try:
                    setattr(settings, name, json.loads(value))
                except (TypeError, ValueError, OverflowError):
                    continue
    finally:
        _restoring = False
