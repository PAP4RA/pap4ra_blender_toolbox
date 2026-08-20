# type: ignore

import bpy
from bpy.props import IntProperty
from bpy.types import StringProperty


class PBTDPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__
    window_pos_x: IntProperty(default=100)
    window_pos_y: IntProperty(default=100)
    window_size_w: IntProperty(default=100)
    window_size_h: IntProperty(default=100)

    # note_temp_path: StringProperty(default="test")

    def draw(self, context):
        layout = self.layout

        row = layout.row(align=True)
        row.label(text="Position X:")
        row.prop(self, "window_pos_x", text="")

        row = layout.row(align=True)
        row.label(text="Position Y:")
        row.prop(self, "window_pos_y", text="")

        row = layout.row(align=True)
        row.label(text="Size Width:")
        row.prop(self, "window_size_w", text="")

        row = layout.row(align=True)
        row.label(text="Size Height:")
        row.prop(self, "window_size_h", text="")


def register():
    # print("debug: preferences module registered")
    bpy.utils.register_class(PBTDPreferences)


def unregister():
    bpy.utils.unregister_class(PBTDPreferences)
