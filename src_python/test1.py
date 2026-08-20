# src_python\test1.py

import bpy

from .ipc import send_request_sync


class PBTD_OT_test1_send(bpy.types.Operator):
    bl_idname = "pbtd.test1_send"
    bl_label = "Send Test1 IPC"
    bl_description = "Rustへtest1リクエストを送信"

    def execute(self, context):
        response = send_request_sync("test1", {"message": "Test1 button pressed"})
        print(f"Python Debug: test1 response -> {response}")
        print("pass await")
        return {"FINISHED"}


class PBTD_PT_test1_panel(bpy.types.Panel):
    bl_label = "Test 1"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "PBT"

    def draw(self, context):
        layout = self.layout
        layout.operator("pbtd.test1_send", text="Test1 送信")


classes = (
    PBTD_OT_test1_send,
    PBTD_PT_test1_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
