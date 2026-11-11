# src_python/preferences/__init__.py
# type: ignore

import uuid

import bpy
from bpy.props import BoolProperty, CollectionProperty, IntProperty
from bpy.types import AddonPreferences

from . import console_flags, window_launcher_prefs


def _sync_console_log_flag(value: bool) -> None:
    console_flags.ipc_console_log = value


def _update_console_log(self, context):
    _sync_console_log_flag(self.ipc_console_log)


class PBTPreferences(AddonPreferences):
    bl_idname = __package__.rsplit(".", 1)[0]

    # --- 開発・デバッグ ---
    ipc_console_log: BoolProperty(
        name="コンソールにデバッグログを表示",
        description="ptbd のログ（Rust Log:）と IPC の送受信ログ（Python Debug:）を Blender のコンソールにも出力する",
        default=False,
        update=_update_console_log,
    )

    # アコーディオン開閉フラグ
    show_window_launcher: BoolProperty(
        name="Window Launcher Settings",
        default=False,
    )

    # --- ウィンドウ指定機能の設定 ---
    window_launcher_presets: CollectionProperty(
        type=window_launcher_prefs.PBTWindowLauncherPreset,
    )
    window_launcher_preset_index: IntProperty(
        default=0,
    )

    def draw(self, context):
        layout = self.layout

        if len(self.window_launcher_presets) == 0:
            item = self.window_launcher_presets.add()
            item.preset_id = str(uuid.uuid4())

        # === 開発・デバッグ ===
        box0 = layout.box()
        box0.label(text="開発・デバッグ", icon="CONSOLE")
        box0.prop(self, "ipc_console_log")

        # === ウィンドウ指定機能 アコーディオン ===
        box2 = layout.box()
        row2 = box2.row()
        icon2 = "TRIA_DOWN" if self.show_window_launcher else "TRIA_RIGHT"
        row2.prop(
            self,
            "show_window_launcher",
            text="ウィンドウ指定起動機能設定",
            icon=icon2,
            emboss=False,
        )

        if self.show_window_launcher:
            window_launcher_prefs.draw_window_launcher_ui(self, box2)


def register():
    for cls in window_launcher_prefs.classes:
        bpy.utils.register_class(cls)
    bpy.utils.register_class(PBTPreferences)

    # 保存済み設定値をランタイムフラグへ初期反映する。
    # update コールバックは変更時にしか発火しないため、起動・再読み込み時はここで合わせる。
    addon_key = PBTPreferences.bl_idname
    if addon_key in bpy.context.preferences.addons:
        prefs = bpy.context.preferences.addons[addon_key].preferences
        _sync_console_log_flag(prefs.ipc_console_log)


def unregister():
    bpy.utils.unregister_class(PBTPreferences)
    for cls in reversed(window_launcher_prefs.classes):
        bpy.utils.unregister_class(cls)
