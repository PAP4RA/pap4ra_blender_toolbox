# type: ignore
# src_python/preferences/__init__.py

import uuid

import bpy
from bpy.props import BoolProperty, CollectionProperty, IntProperty, StringProperty
from bpy.types import AddonPreferences

from . import note_opener_prefs, window_launcher_prefs


class PBTPreferences(AddonPreferences):
    bl_idname = __package__.rsplit(".", 1)[0]

    # アコーディオン開閉フラグ
    show_md_opener: BoolProperty(
        name="Note Opener Settings",
        default=True,
    )
    show_window_launcher: BoolProperty(
        name="Window Launcher Settings",
        default=False,
    )

    # --- Noteを開く機能の設定 ---
    md_output_dir: StringProperty(
        name="Output Directory",
        subtype="DIR_PATH",
        default="//",
    )
    md_filename: StringProperty(
        name="File Name",
        default="note.md",
    )
    md_template_file: StringProperty(
        name="Template File",
        subtype="FILE_PATH",
        default="",
    )

    # --- ウィンドウ指定機能の設定 ---
    window_launcher_presets: CollectionProperty(  # <- new
        type=window_launcher_prefs.PBTWindowLauncherPreset,  # <- new
    )
    window_launcher_preset_index: IntProperty(  # <- new
        default=0,
    )

    def draw(self, context):
        layout = self.layout

        if len(self.window_launcher_presets) == 0:  # <- new
            item = self.window_launcher_presets.add()  # <- new
            item.preset_id = str(uuid.uuid4())

        # === Noteを開く機能 アコーディオン ===
        box1 = layout.box()
        row1 = box1.row()
        icon1 = "TRIA_DOWN" if self.show_md_opener else "TRIA_RIGHT"
        row1.prop(
            self,
            "show_md_opener",
            text="Noteを作成・開く機能設定",
            icon=icon1,
            emboss=False,
        )

        if self.show_md_opener:
            note_opener_prefs.draw_note_opener_ui(self, box1)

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
