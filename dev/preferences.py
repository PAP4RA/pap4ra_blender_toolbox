# type: ignore
# src_python/preferences.py

import uuid

import bpy
from bpy.props import (
    BoolProperty,
    CollectionProperty,
    EnumProperty,
    IntProperty,
    StringProperty,
)
from bpy.types import AddonPreferences, Operator, PropertyGroup, UIList


# -------------------------------------------------------------------
# ウィンドウプリセット用 PropertyGroup
# -------------------------------------------------------------------
class PBTDWindowPreset(PropertyGroup):
    preset_id: StringProperty(
        name="ID",
        default="",
    )
    name: StringProperty(
        name="Name",
        default="New Preset",
    )
    view_type: EnumProperty(
        name="View Type",
        items=[
            ("VIEW_3D", "3D Viewport", "3D Viewport window"),
            ("PROPERTIES", "Properties", "Properties window"),
            ("OUTLINER", "Outliner", "Outliner window"),
            ("NODE_EDITOR", "Node Editor", "Node Editor window"),
            ("TEXT_EDITOR", "Text Editor", "Text Editor window"),
        ],
        default="VIEW_3D",
    )
    pos_x: IntProperty(
        name="X",
        default=100,
    )
    pos_y: IntProperty(
        name="Y",
        default=100,
    )
    width: IntProperty(
        name="Width",
        default=800,
        min=100,
    )
    height: IntProperty(
        name="Height",
        default=600,
        min=100,
    )


# -------------------------------------------------------------------
# プリセットリスト用 UIList
# -------------------------------------------------------------------
class PBTD_UL_WindowPresetList(UIList):
    def draw_item(
        self, context, layout, data, item, icon, active_data, active_propname, index
    ):
        if self.layout_type in {"DEFAULT", "COMPACT"}:
            layout.prop(item, "name", text="", emboss=False)
            layout.prop(item, "view_type", text="")
        elif self.layout_type == "GRID":
            layout.alignment = "CENTER"
            layout.label(text=item.name)


# -------------------------------------------------------------------
# プリセット追加・削除用オペレーター
# -------------------------------------------------------------------
class PBTD_OT_AddWindowPreset(Operator):
    bl_idname = "pbtd.add_window_preset"
    bl_label = "Add Window Preset"

    def execute(self, context):
        prefs = context.preferences.addons[__package__].preferences
        item = prefs.window_presets.add()
        item.preset_id = str(uuid.uuid4())
        item.name = f"Preset {len(prefs.window_presets)}"
        prefs.window_preset_index = len(prefs.window_presets) - 1
        return {"FINISHED"}


class PBTD_OT_RemoveWindowPreset(Operator):
    bl_idname = "pbtd.remove_window_preset"
    bl_label = "Remove Window Preset"

    @classmethod
    def poll(cls, context):
        prefs = context.preferences.addons[__package__].preferences
        return len(prefs.window_presets) > 1  # 最低1行は残す

    def execute(self, context):
        prefs = context.preferences.addons[__package__].preferences
        prefs.window_presets.remove(prefs.window_preset_index)
        prefs.window_preset_index = max(0, prefs.window_preset_index - 1)
        return {"FINISHED"}


# -------------------------------------------------------------------
# メイン Preferences
# -------------------------------------------------------------------
class PBTDPreferences(AddonPreferences):
    bl_idname = __package__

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
    window_presets: CollectionProperty(
        type=PBTDWindowPreset,
    )
    window_preset_index: IntProperty(
        default=0,
    )

    def draw(self, context):
        layout = self.layout

        # 初期状態で空なら1行自動生成する保証
        if len(self.window_presets) == 0:
            item = self.window_presets.add()
            item.preset_id = str(uuid.uuid4())

        # === 1. Noteを開く機能 アコーディオン ===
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
            col = box1.column(align=True)
            col.prop(self, "md_output_dir")
            col.prop(self, "md_filename")
            col.prop(self, "md_template_file")

        # === 2. ウィンドウ指定機能 アコーディオン ===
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
            # プリセット一覧（UIList）と操作ボタン
            row = box2.row()
            row.template_list(
                "PBTD_UL_WindowPresetList",
                "",
                self,
                "window_presets",
                self,
                "window_preset_index",
                rows=3,
            )

            col_btn = row.column(align=True)
            col_btn.operator("pbtd.add_window_preset", icon="ADD", text="")
            col_btn.operator("pbtd.remove_window_preset", icon="REMOVE", text="")

            # 選択中プリセットの詳細編集領域
            if self.window_presets and self.window_preset_index < len(
                self.window_presets
            ):
                active_preset = self.window_presets[self.window_preset_index]

                detail_box = box2.box()
                detail_box.label(
                    text=f"Preset Details (ID: {active_preset.preset_id})",
                    icon="PRESET",
                )

                col = detail_box.column(align=True)
                col.prop(active_preset, "name")
                col.prop(active_preset, "view_type")

                row_pos = detail_box.row(align=True)
                row_pos.prop(active_preset, "pos_x")
                row_pos.prop(active_preset, "pos_y")

                row_size = detail_box.row(align=True)
                row_size.prop(active_preset, "width")
                row_size.prop(active_preset, "height")


# -------------------------------------------------------------------
# クラス登録一覧
# -------------------------------------------------------------------
classes = (
    PBTDWindowPreset,
    PBTD_UL_WindowPresetList,
    PBTD_OT_AddWindowPreset,
    PBTD_OT_RemoveWindowPreset,
    PBTDPreferences,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
