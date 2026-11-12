# src/logger.py

import logging
import sys
from typing import ClassVar

assert __package__ is not None
_ROOT_NAME = __package__
_IPC_NAME = _ROOT_NAME + ".ipc"

_handler: logging.Handler | None = None

# デバッグ表示のトグル（正は AddonPreferences のプロパティ側）
_debug_enabled: bool = True
_ipc_debug_enabled: bool = False


class _ColorFormatter(logging.Formatter):
    """レベル名だけに、事実上の標準配色で色を付ける。"""

    _COLORS: ClassVar[dict[int, str]] = {
        logging.DEBUG: "\033[36m",  # シアン
        logging.INFO: "\033[32m",  # 緑
        logging.WARNING: "\033[33m",  # 黄
        logging.ERROR: "\033[31m",  # 赤
        logging.CRITICAL: "\033[31;47m",  # 赤字・白背景
    }
    _RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        color = self._COLORS.get(record.levelno)
        if color is None:
            return super().format(record)
        original = record.levelname
        record.levelname = f"{color}{original}{self._RESET}"
        try:
            return super().format(record)
        finally:
            record.levelname = original


class _VisibilityFilter(logging.Filter):
    """WARNING 以上は常時、DEBUG / INFO はトグルと発生源で出し分ける。"""

    def filter(self, record: logging.LogRecord) -> bool:
        if record.levelno >= logging.WARNING:
            return True
        if not _debug_enabled:
            return False
        if record.name == _IPC_NAME or record.name.startswith(_IPC_NAME + "."):
            return _ipc_debug_enabled
        return True


def setup() -> None:
    """アドオン全体の親ロガーへ、コンソール出力の設定を1回だけ行う。"""
    global _handler
    root = logging.getLogger(_ROOT_NAME)
    root.setLevel(logging.DEBUG)
    root.propagate = False

    # リロードで setup が再実行されても、ハンドラが二重に付かないようにする
    for h in list(root.handlers):
        if h.name == "ptbl_debug":
            root.removeHandler(h)
            h.close()

    _handler = logging.StreamHandler(sys.stderr)
    _handler.name = "ptbl_debug"
    _handler.setFormatter(_ColorFormatter("[PTBL] %(levelname)s %(name)s: %(message)s"))
    _handler.setLevel(logging.DEBUG)
    _handler.addFilter(_VisibilityFilter())
    root.addHandler(_handler)


def set_debug_enabled(enabled: bool) -> None:
    """全体のデバッグ表示トグル（ipc を含む全モジュールが対象）。"""
    global _debug_enabled
    _debug_enabled = enabled


def set_ipc_debug_enabled(enabled: bool) -> None:
    """ipc のデバッグ表示トグル（debug_enabled が ON の範囲内でのみ効く）。"""
    global _ipc_debug_enabled
    _ipc_debug_enabled = enabled
