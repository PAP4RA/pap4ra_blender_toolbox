# type: ignore
# src_python/preferences/__init__.py

import uuid

import bpy
from bpy.props import BoolProperty, CollectionProperty, IntProperty
from bpy.types import AddonPreferences

from . import window_launcher_prefs


class PBTPreferences(AddonPreferences):
    bl_idname = __package__.rsplit(".", 1)[0]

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


def unregister():
    bpy.utils.unregister_class(PBTPreferences)
    for cls in reversed(window_launcher_prefs.classes):
        bpy.utils.unregister_class(cls)
