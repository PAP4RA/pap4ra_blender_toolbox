# src/preferences/console_log_prefs.py

from .. import state


def sync_console_log_flag(value: bool) -> None:
    state.ipc_console_log_flag = value


def update_console_log(self, context):
    sync_console_log_flag(self.ipc_console_log)


def draw_console_log_ui(prefs, layout):
    box = layout.box()
    box.label(text="開発・デバッグ", icon="CONSOLE")
    box.prop(prefs, "ipc_console_log")
