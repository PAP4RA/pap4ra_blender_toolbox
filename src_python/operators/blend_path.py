# src_python\operators\blend_path.py

import os

import bpy


class WM_OT_CopyBlendPath(bpy.types.Operator):
    bl_idname = "pbt.get_blend_path"
    bl_label = "Copy Blend File Path"

    def execute(self, context):
        filepath = bpy.data.filepath
        if not filepath:
            self.report({"WARNING"}, "File is not saved.")
            return {"CANCELLED"}

        context.window_manager.clipboard = filepath
        self.report({"INFO"}, "Blend file path copied.")
        return {"FINISHED"}


class WM_OT_OpenBlendDirectory(bpy.types.Operator):
    bl_idname = "pbt.open_blend_directory"
    bl_label = "Open Blend Directory"

    def execute(self, context):
        filepath = bpy.data.filepath
        if not filepath:
            self.report({"WARNING"}, "File is not saved.")
            return {"CANCELLED"}

        dirname = os.path.dirname(filepath)
        os.startfile(dirname)
        self.report({"INFO"}, "Opened directory.")
        return {"FINISHED"}


classes = (
    WM_OT_CopyBlendPath,
    WM_OT_OpenBlendDirectory,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
