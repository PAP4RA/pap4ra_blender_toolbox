# src/preferences/__init__.py

from . import addon_preferences, debug_log_prefs, window_launcher_prefs


def register():
    window_launcher_prefs.register()
    addon_preferences.register()
    debug_log_prefs.register()


def unregister():
    debug_log_prefs.unregister()
    addon_preferences.unregister()
    window_launcher_prefs.unregister()
