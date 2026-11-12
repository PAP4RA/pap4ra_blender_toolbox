# src/preferences/__init__.py

from . import addon_preferences, window_launcher_prefs


def register():
    window_launcher_prefs.register()
    addon_preferences.register()


def unregister():
    addon_preferences.unregister()
    window_launcher_prefs.unregister()
