# src_python\test2.py

import bpy

from .ipc import send_request


class PBTD_OT_test2_send(bpy.types.Operator):
    bl_idname = "pbtd.test2_send"
    bl_label = "Send Test2 IPC"
    bl_description = "Rustへtest2リクエストを送信"

    def execute(self, context):
        send_request("test2", {"message": "Test2 button pressed"})
        return {"FINISHED"}


class PBTD_PT_test2_panel(bpy.types.Panel):
    bl_label = "Test 2"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "PBT"

    def draw(self, context):
        layout = self.layout
        layout.operator("pbtd.test2_send", text="Test2 送信")


classes = (
    PBTD_OT_test2_send,
    PBTD_PT_test2_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
