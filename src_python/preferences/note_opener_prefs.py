# type: ignore
# src_python/preferences/note_opener_prefs.py


def draw_note_opener_ui(prefs, layout):
    col = layout.column(align=True)
    col.prop(prefs, "md_output_dir")
    col.prop(prefs, "md_filename")
    col.prop(prefs, "md_template_file")
