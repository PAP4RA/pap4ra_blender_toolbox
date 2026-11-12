# src/preferences/debug_log_prefs.py

import bpy

from .. import logger

assert __package__ is not None
_PACKAGE_NAME = __package__.rsplit(".", 1)[0]


def sync_debug_log(prefs) -> None:
    """設定値をロガー側へ反映する（初期同期と update の共通処理）。"""
    logger.set_debug_enabled(prefs.debug_log)
    logger.set_ipc_debug_enabled(prefs.ipc_debug_log)


def update_debug_log(self, context):
    sync_debug_log(self)


def draw_debug_log_ui(prefs, layout):
    box = layout.box()
    box.label(text="開発・デバッグ", icon="CONSOLE")
    box.prop(prefs, "debug_log")
    row = box.row()
    row.enabled = prefs.debug_log
    row.prop(prefs, "ipc_debug_log")


def register():
    addon = bpy.context.preferences.addons.get(_PACKAGE_NAME)
    if addon is not None:
        sync_debug_log(addon.preferences)


def unregister():
    pass
