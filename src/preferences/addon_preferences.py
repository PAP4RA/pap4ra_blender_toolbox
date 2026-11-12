# src/preferences/addon_preferences.py

import bpy
from bpy.props import BoolProperty, CollectionProperty, IntProperty
from bpy.types import AddonPreferences

from . import console_log_prefs, window_launcher_prefs

assert __package__ is not None
_PACKAGE_NAME = __package__.rsplit(".", 1)[0]


class PTBLPreferences(AddonPreferences):
    bl_idname = _PACKAGE_NAME

    # --- 開発・デバッグ ---
    ipc_console_log: BoolProperty(
        name="コンソールにデバッグログを表示",
        description="ptbd のログ（Rust Log:）と IPC の送受信ログ（Python Debug:）を Blender のコンソールにも出力する",
        default=False,
        update=console_log_prefs.update_console_log,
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
        console_log_prefs.draw_console_log_ui(self, layout)
        window_launcher_prefs.draw_window_launcher_ui(self, layout)


def register():
    bpy.utils.register_class(PTBLPreferences)

    addon_key = PTBLPreferences.bl_idname
    if addon_key in bpy.context.preferences.addons:
        prefs = bpy.context.preferences.addons[addon_key].preferences
        console_log_prefs.sync_console_log_flag(prefs.ipc_console_log)


def unregister():
    bpy.utils.unregister_class(PTBLPreferences)
