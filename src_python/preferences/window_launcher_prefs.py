# type: ignore
# src_python/preferences/window_launcher_prefs.py

import uuid

import bpy
from bpy.props import EnumProperty, IntProperty, StringProperty
from bpy.types import Operator, PropertyGroup, UIList


# -------------------------------------------------------------------
# 動的オペレーター更新用ヘルパー関数
# -------------------------------------------------------------------
def trigger_operator_update(self, context):
    """プリセット変更時に動的オペレーターの再登録を実行する"""
    try:
        from ..operators.window_launcher import update_dynamic_operators

        update_dynamic_operators()
    except Exception as e:
        print(f"[PBT] Failed to update dynamic operators: {e}")


# -------------------------------------------------------------------
# 動的 Enum コールバック関数
# -------------------------------------------------------------------
def get_view_type_items(self, context):
    """Blenderに存在する全Space Type（ビュー）をAPIから動的取得"""
    items = []
    if not hasattr(bpy.types, "Space"):
        return items

    rna_prop = bpy.types.Space.bl_rna.properties.get("type")
    if rna_prop:
        for enum_item in rna_prop.enum_items:
            # 汎用/内部用特殊スペースを除外してリスト化
            if enum_item.identifier not in {"EMPTY", "STATUSBAR", "TOPBAR"}:
                items.append(
                    (
                        enum_item.identifier,
                        enum_item.name,
                        enum_item.description,
                        enum_item.icon,
                        enum_item.value,
                    )
                )
    return items


def get_sub_mode_items(self, context):
    """選択された view_type に応じて詳細モードを動的取得"""
    items = [("NONE", "Default / None", "Default mode or no sub-mode", "NONE", 0)]

    view_type = self.view_type

    # 1. 3D Viewport の 3D操作モード (Object, Edit, Sculpt等)
    if view_type == "VIEW_3D":
        rna_prop = bpy.types.Object.bl_rna.properties.get("mode")
        if rna_prop:
            for idx, enum_item in enumerate(rna_prop.enum_items, start=1):
                items.append(
                    (
                        enum_item.identifier,
                        enum_item.name,
                        enum_item.description,
                        enum_item.icon,
                        idx,
                    )
                )

    # 2. Outliner の表示モード (View Layer, Orphan Data, Scenes等)
    elif view_type == "OUTLINER":
        rna_prop = bpy.types.SpaceOutliner.bl_rna.properties.get("display_mode")
        if rna_prop:
            for idx, enum_item in enumerate(rna_prop.enum_items, start=1):
                items.append(
                    (
                        enum_item.identifier,
                        enum_item.name,
                        enum_item.description,
                        enum_item.icon,
                        idx,
                    )
                )

    # 3. Node Editor のツリータイプ (Shader, Compositor, Geometry Nodes等)
    elif view_type == "NODE_EDITOR":
        rna_prop = bpy.types.SpaceNodeEditor.bl_rna.properties.get("tree_type")
        if rna_prop:
            for idx, enum_item in enumerate(rna_prop.enum_items, start=1):
                items.append(
                    (
                        enum_item.identifier,
                        enum_item.name,
                        enum_item.description,
                        enum_item.icon,
                        idx,
                    )
                )

    # 4. Image / UV Editor のモード (VIEW, EDIT)
    elif view_type == "IMAGE_EDITOR":
        rna_prop = bpy.types.SpaceImageEditor.bl_rna.properties.get("mode")
        if rna_prop:
            for idx, enum_item in enumerate(rna_prop.enum_items, start=1):
                items.append(
                    (
                        enum_item.identifier,
                        enum_item.name,
                        enum_item.description,
                        enum_item.icon,
                        idx,
                    )
                )

    # 5. File Browser / Asset Browser のタイプ
    elif view_type == "FILE_BROWSER":
        rna_prop = bpy.types.SpaceFileBrowser.bl_rna.properties.get("browse_mode")
        if rna_prop:
            for idx, enum_item in enumerate(rna_prop.enum_items, start=1):
                items.append(
                    (
                        enum_item.identifier,
                        enum_item.name,
                        enum_item.description,
                        enum_item.icon,
                        idx,
                    )
                )

    return items


# -------------------------------------------------------------------
# ウィンドウプリセット用 PropertyGroup
# -------------------------------------------------------------------
class PBTWindowLauncherPreset(PropertyGroup):
    preset_id: StringProperty(
        name="ID",
        default="",
    )
    name: StringProperty(
        name="Name",
        default="New Preset",
        update=trigger_operator_update,  # 名前変更時にF3コマンド名を更新
    )
    view_type: EnumProperty(
        name="View Type",
        items=get_view_type_items,
        default=1,
    )
    sub_mode: EnumProperty(
        name="Sub Mode",
        items=get_sub_mode_items,
        default=0,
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
class PBT_UL_WindowLauncherPresetList(UIList):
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
class PBT_OT_AddWindowLauncherPreset(Operator):
    bl_idname = "pbt.add_window_launcher_preset"
    bl_label = "Add Window Launcher Preset"

    def execute(self, context):
        package_name = __package__.rsplit(".", 1)[0]
        prefs = context.preferences.addons[package_name].preferences
        item = prefs.window_launcher_presets.add()
        item.preset_id = str(uuid.uuid4())
        item.name = f"Preset {len(prefs.window_launcher_presets)}"
        prefs.window_launcher_preset_index = len(prefs.window_launcher_presets) - 1

        trigger_operator_update(self, context)  # 動的オペレーター再登録
        return {"FINISHED"}


class PBT_OT_RemoveWindowLauncherPreset(Operator):
    bl_idname = "pbt.remove_window_launcher_preset"
    bl_label = "Remove Window Launcher Preset"

    @classmethod
    def poll(cls, cls_context):
        package_name = __package__.rsplit(".", 1)[0]
        prefs = cls_context.preferences.addons[package_name].preferences
        return len(prefs.window_launcher_presets) > 1

    def execute(self, context):
        package_name = __package__.rsplit(".", 1)[0]
        prefs = context.preferences.addons[package_name].preferences
        prefs.window_launcher_presets.remove(prefs.window_launcher_preset_index)
        prefs.window_launcher_preset_index = max(
            0, prefs.window_launcher_preset_index - 1
        )

        trigger_operator_update(self, context)  # 動的オペレーター再登録
        return {"FINISHED"}


# -------------------------------------------------------------------
# UI描画ロジック
# -------------------------------------------------------------------
def draw_window_launcher_ui(prefs, layout):
    row = layout.row()
    row.template_list(
        "PBT_UL_WindowLauncherPresetList",
        "",
        prefs,
        "window_launcher_presets",
        prefs,
        "window_launcher_preset_index",
        rows=3,
    )

    col_btn = row.column(align=True)
    col_btn.operator("pbt.add_window_launcher_preset", icon="ADD", text="")
    col_btn.operator("pbt.remove_window_launcher_preset", icon="REMOVE", text="")

    if prefs.window_launcher_presets and prefs.window_launcher_preset_index < len(
        prefs.window_launcher_presets
    ):
        active_preset = prefs.window_launcher_presets[
            prefs.window_launcher_preset_index
        ]

        detail_box = layout.box()
        detail_box.label(
            text=f"Preset Details (ID: {active_preset.preset_id})",
            icon="PRESET",
        )

        col = detail_box.column(align=True)
        col.prop(active_preset, "name")
        col.prop(active_preset, "view_type")

        # Sub Modeの選択肢が Default/None 以外にも存在する場合のみUI表示
        sub_items = get_sub_mode_items(active_preset, None)
        if len(sub_items) > 1:
            col.prop(active_preset, "sub_mode")

        row_pos = detail_box.row(align=True)
        row_pos.prop(active_preset, "pos_x")
        row_pos.prop(active_preset, "pos_y")

        row_size = detail_box.row(align=True)
        row_size.prop(active_preset, "width")
        row_size.prop(active_preset, "height")


classes = (
    PBTWindowLauncherPreset,
    PBT_UL_WindowLauncherPresetList,
    PBT_OT_AddWindowLauncherPreset,
    PBT_OT_RemoveWindowLauncherPreset,
)
