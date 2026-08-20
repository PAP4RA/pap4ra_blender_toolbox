# type: ignore
# src_python/operators/__init__.py

from . import window_launcher


def register():
    window_launcher.register()


def unregister():
    window_launcher.unregister()
