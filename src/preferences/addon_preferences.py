# src/preferences/addon_preferences.py

import bpy
from bpy.props import BoolProperty, CollectionProperty, IntProperty
from bpy.types import AddonPreferences

from . import debug_log_prefs, window_launcher_prefs

assert __package__ is not None
_PACKAGE_NAME = __package__.rsplit(".", 1)[0]


class PTBLPreferences(AddonPreferences):
    bl_idname = _PACKAGE_NAME

    # --- 開発・デバッグ ---
    debug_log: BoolProperty(
        name="デバッグログ",
        default=True,
        update=debug_log_prefs.update_debug_log,
    )
    ipc_debug_log: BoolProperty(
        name="IPCデバッグログ",
        default=False,
        update=debug_log_prefs.update_debug_log,
    )

    # アコーディオン開閉フラグ
    show_window_launcher: BoolProperty(
        name="Window Launcher Settings",
        default=False,
    )

    # --- ウィンドウ指定機能の設定 ---
    window_launcher_presets: CollectionProperty(
        type=window_launcher_prefs.PTBLWindowLauncherPreset,
    )
    window_launcher_preset_index: IntProperty(
        default=0,
    )

    def draw(self, context):
        layout = self.layout
        debug_log_prefs.draw_debug_log_ui(self, layout)
        window_launcher_prefs.draw_window_launcher_ui(self, layout)


def register():
    bpy.utils.register_class(PTBLPreferences)


def unregister():
    bpy.utils.unregister_class(PTBLPreferences)
