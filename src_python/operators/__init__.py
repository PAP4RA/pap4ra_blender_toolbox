# type: ignore
# src_python/operators/__init__.py

from . import blend_path, window_launcher, window_opener


def register():
    window_launcher.register()
    window_opener.register()
    blend_path.register()


def unregister():
    window_launcher.unregister()
    window_opener.unregister()
    blend_path.unregister()
