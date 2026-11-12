# src/operators/window_opener.py

import logging
import os

import bpy
from bpy.props import StringProperty
from bpy.types import Operator

from ..ipc import send_request_async, send_request_sync

_log = logging.getLogger(__name__)


class PTBL_OT_WindowOpener(Operator):
    bl_idname = "ptbl.wop"
    bl_label = "Window Opener"

    # パラメータ定義
    ui_type: StringProperty(name="UI Type", default="VIEW_3D")
    sub_mode: StringProperty(name="Sub Mode", default="")
    object_mode: StringProperty(name="Object Mode", default="")

    # 配置用パラメータ（Rust側でのウィンドウリサイズ・位置指定用）
    pos_x: bpy.props.IntProperty(name="Pos X", default=100)
    pos_y: bpy.props.IntProperty(name="Pos Y", default=100)
    width: bpy.props.IntProperty(name="Width", default=800)
    height: bpy.props.IntProperty(name="Height", default=600)

    def execute(self, context):
        current_pid = os.getpid()

        # Rustへ事前状態の保存を要求 (wl_prepare)
        prepare_req = {
            "pid": current_pid,
        }
        res_prepare = send_request_sync("wl_prepare", prepare_req)
        if not res_prepare or res_prepare.get("status") != "ok":
            _log.warning(f"wl_prepare failed or timed out: {res_prepare}")

        # 新規ウィンドウ生成
        bpy.ops.wm.window_new()
        area = context.window_manager.windows[-1].screen.areas[0]

        # ui_typeの変更
        area.ui_type = self.ui_type
        space = area.spaces.active

        # space固有プロパティ（sub_mode）の適用
        if self.sub_mode and self.sub_mode != "NONE":
            if hasattr(space, "tree_type"):
                space.tree_type = self.sub_mode
            elif hasattr(space, "display_mode"):
                space.display_mode = self.sub_mode
            elif hasattr(space, "mode"):
                space.mode = self.sub_mode
            elif hasattr(space, "browse_mode"):
                space.browse_mode = self.sub_mode

        # オブジェクトモード（object_mode）の適用
        if (
            self.object_mode
            and self.ui_type == "VIEW_3D"
            and bpy.ops.object.mode_set.poll()  # pyright: ignore[reportCallIssue] fake bpy定義エラー 20261112_173801
        ):
            bpy.ops.object.mode_set(mode=self.object_mode)

        # Rustへ差分検出と配置適用を要求 (wl_apply)
        apply_req = {
            "pid": current_pid,
            "x": self.pos_x,
            "y": self.pos_y,
            "width": self.width,
            "height": self.height,
        }
        send_request_async("wl_apply", apply_req)

        return {"FINISHED"}


classes = (PTBL_OT_WindowOpener,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
