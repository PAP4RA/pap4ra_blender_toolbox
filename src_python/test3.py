# src_python\test3.py

import bpy

from .ipc import send_request


class PBTD_OT_test3_send(bpy.types.Operator):
    bl_idname = "pbtd.test3_send"
    bl_label = "Send Test3 IPC"
    bl_description = "Rustへtest3リクエストを送信"

    def execute(self, context):
        send_request("test3", {"message": "Test3 button pressed"})
        return {"FINISHED"}


class PBTD_PT_test3_panel(bpy.types.Panel):
    bl_label = "Test 3"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "PBT"

    def draw(self, context):
        layout = self.layout
        layout.operator("pbtd.test3_send", text="Test3 送信")


classes = (
    PBTD_OT_test3_send,
    PBTD_PT_test3_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
