# src/preferences/window_launcher_prefs.py

import logging
import uuid

import bpy
from bpy.props import EnumProperty, IntProperty, StringProperty
from bpy.types import Operator, PropertyGroup, UIList

assert __package__ is not None
_PACKAGE_NAME = __package__.rsplit(".", 1)[0]

_log = logging.getLogger(__name__)


# -------------------------------------------------------------------
# 動的オペレーター更新用ヘルパー関数
# -------------------------------------------------------------------
def trigger_operator_update(self, context):
    """プリセット変更時に動的オペレーターの再登録を実行する"""
    try:
        from ..operators.window_launcher import update_dynamic_operators

        update_dynamic_operators()
    except Exception:  # noqa: BLE001
        _log.exception("Failed to update dynamic operators")


# -------------------------------------------------------------------
# フォールバック用 UI Type 固定リスト（起動直後の API 未準備対策）
# -------------------------------------------------------------------
FALLBACK_UI_TYPES = [
    ("VIEW_3D", "3D Viewport", "3D Viewport", "VIEW3D", 1),
    ("IMAGE_EDITOR", "Image Editor", "Image Editor", "IMAGE_DATA", 2),
    ("UV", "UV Editor", "UV Editor", "UV", 3),
    ("CompositorNodeTree", "Compositor", "Compositor", "NODE_COMPOSITING", 4),
    (
        "TextureNodeTree",
        "Texture Node Editor",
        "Texture Node Editor",
        "NODE_TEXTURE",
        5,
    ),
    ("GeometryNodeTree", "Geometry Node Editor", "Geometry Node Editor", "NODETREE", 6),
    ("ShaderNodeTree", "Shader Editor", "Shader Editor", "NODE_MATERIAL", 7),
    ("SEQUENCE", "Video Sequencer", "Video Sequencer", "SEQUENCE", 8),
    ("CLIP", "Movie Clip Editor", "Movie Clip Editor", "TRACKER", 9),
    ("DOPESHEET_BOOKMARKS", "Dope Sheet", "Dope Sheet", "ACTION", 10),
    ("GRAPH", "Graph Editor", "Graph Editor", "GRAPH", 11),
    ("NLA", "Nonlinear Animation", "Nonlinear Animation", "NLA", 12),
    ("TEXT_EDITOR", "Text Editor", "Text Editor", "TEXT", 13),
    ("CONSOLE", "Python Console", "Python Console", "CONSOLE", 14),
    ("INFO", "Info", "Info", "INFO", 15),
    ("OUTLINER", "Outliner", "Outliner", "OUTLINER", 16),
    ("PROPERTIES", "Properties", "Properties", "PROPERTIES", 17),
    ("FILES", "File Browser", "File Browser", "FILEBROWSER", 18),
    ("ASSETS", "Asset Browser", "Asset Browser", "ASSET_MANAGER", 19),
    ("SPREADSHEET", "Spreadsheet", "Spreadsheet", "SPREADSHEET", 20),
    ("PREFERENCES", "Preferences", "Preferences", "PREFERENCES", 21),
]


# -------------------------------------------------------------------
# 動的 Enum コールバック関数
# -------------------------------------------------------------------
def get_view_type_items(self, context):
    """Blenderに存在する全 ui_type（UI上のエリア名）をAPIから動的取得（失敗時はフォールバック）"""
    items = []

    if hasattr(bpy.types, "Area"):
        rna_prop: bpy.types.EnumProperty | None = bpy.types.Area.bl_rna.properties.get(
            "ui_type"
        )
        if rna_prop and rna_prop.enum_items:
            for enum_item in rna_prop.enum_items:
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

    # APIから取得できなかった場合はフォールバックリストを使用
    if not items:
        items = FALLBACK_UI_TYPES

    return items


def get_sub_mode_items(self, context):
    """選択された ui_type に応じて詳細モードを動的取得"""
    items = [("NONE", "Default / None", "Default mode or no sub-mode", "NONE", 0)]

    view_type = self.view_type

    # 1. 3D Viewport の 3D操作モード (Object, Edit, Sculpt等)
    if view_type == "VIEW_3D":
        if hasattr(bpy.types, "Object"):
            rna_prop = bpy.types.Object.bl_rna.properties.get("mode")
            if rna_prop and rna_prop.enum_items:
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
        if hasattr(bpy.types, "SpaceOutliner"):
            rna_prop = bpy.types.SpaceOutliner.bl_rna.properties.get("display_mode")
            if rna_prop and rna_prop.enum_items:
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

    # 3. Image / UV Editor のモード (VIEW, EDIT)
    elif view_type in {"IMAGE_EDITOR", "UV"}:
        if hasattr(bpy.types, "SpaceImageEditor"):
            rna_prop = bpy.types.SpaceImageEditor.bl_rna.properties.get("mode")
            if rna_prop and rna_prop.enum_items:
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

    # 4. File / Asset Browser の参照モード
    elif view_type in {"FILES", "FILE_BROWSER", "ASSETS", "ASSET_BROWSER"} and hasattr(
        bpy.types, "SpaceFileBrowser"
    ):
        rna_prop = bpy.types.SpaceFileBrowser.bl_rna.properties.get("browse_mode")
        if rna_prop and rna_prop.enum_items:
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
class PTBLWindowLauncherPreset(PropertyGroup):
    preset_id: StringProperty(
        name="ID",
        default="",
        update=trigger_operator_update,
    )
    name: StringProperty(
        name="Name",
        default="New Preset",
        update=trigger_operator_update,
    )
    view_type: EnumProperty(
        name="View Type",
        items=get_view_type_items,
        default=0,
        update=trigger_operator_update,
    )
    sub_mode: EnumProperty(
        name="Sub Mode",
        items=get_sub_mode_items,
        default=0,
        update=trigger_operator_update,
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
class PTBL_UL_WindowLauncherPresetList(UIList):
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
class PTBL_OT_AddWindowLauncherPreset(Operator):
    bl_idname = "ptbl.add_window_launcher_preset"
    bl_label = "Add Window Launcher Preset"

    def execute(self, context):
        package_name = _PACKAGE_NAME
        prefs = context.preferences.addons[package_name].preferences
        item = prefs.window_launcher_presets.add()
        item.preset_id = str(uuid.uuid4())
        item.name = f"Preset {len(prefs.window_launcher_presets)}"
        prefs.window_launcher_preset_index = len(prefs.window_launcher_presets) - 1

        trigger_operator_update(self, context)
        return {"FINISHED"}


class PTBL_OT_RemoveWindowLauncherPreset(Operator):
    bl_idname = "ptbl.remove_window_launcher_preset"
    bl_label = "Remove Window Launcher Preset"

    @classmethod
    def poll(cls, cls_context):
        package_name = _PACKAGE_NAME
        prefs = cls_context.preferences.addons[package_name].preferences
        return len(prefs.window_launcher_presets) > 1

    def execute(self, context):
        package_name = _PACKAGE_NAME
        prefs = context.preferences.addons[package_name].preferences
        prefs.window_launcher_presets.remove(prefs.window_launcher_preset_index)
        prefs.window_launcher_preset_index = max(
            0, prefs.window_launcher_preset_index - 1
        )

        trigger_operator_update(self, context)
        return {"FINISHED"}


# -------------------------------------------------------------------
# UI描画ロジック
# -------------------------------------------------------------------
def draw_window_launcher_ui(prefs, layout):
    # プリセットが1件も無い場合は自動で作る
    if len(prefs.window_launcher_presets) == 0:
        item = prefs.window_launcher_presets.add()
        item.preset_id = str(uuid.uuid4())

    box = layout.box()
    row_header = box.row()
    icon = "TRIA_DOWN" if prefs.show_window_launcher else "TRIA_RIGHT"
    row_header.prop(
        prefs,
        "show_window_launcher",
        text="ウィンドウ指定起動機能設定",
        icon=icon,
        emboss=False,
    )

    if not prefs.show_window_launcher:
        return

    row = box.row()
    row.template_list(
        "PTBL_UL_WindowLauncherPresetList",
        "",
        prefs,
        "window_launcher_presets",
        prefs,
        "window_launcher_preset_index",
        rows=3,
    )

    col_btn = row.column(align=True)
    col_btn.operator("ptbl.add_window_launcher_preset", icon="ADD", text="")
    col_btn.operator("ptbl.remove_window_launcher_preset", icon="REMOVE", text="")

    if prefs.window_launcher_presets and prefs.window_launcher_preset_index < len(
        prefs.window_launcher_presets
    ):
        active_preset = prefs.window_launcher_presets[
            prefs.window_launcher_preset_index
        ]

        detail_box = box.box()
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
    PTBLWindowLauncherPreset,
    PTBL_UL_WindowLauncherPresetList,
    PTBL_OT_AddWindowLauncherPreset,
    PTBL_OT_RemoveWindowLauncherPreset,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
