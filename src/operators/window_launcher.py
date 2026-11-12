# src/operators/window_launcher.py

import os
import re

import bpy
from bpy.props import StringProperty
from bpy.types import Operator

from ..ipc import send_request_async, send_request_sync

assert __package__ is not None
_PACKAGE_NAME = __package__.rsplit(".", 1)[0]

# 動的生成したクラスを追跡・保持するリスト
dynamic_classes = []

# -------------------------------------------------------------------
# 旧識別子や表記揺れを正しく変換するマッピング
# -------------------------------------------------------------------
UI_TYPE_MAP = {
    "FILE_BROWSER": "FILES",
    "ASSET_BROWSER": "ASSETS",
    "ASSET": "ASSETS",
}


# -------------------------------------------------------------------
# ビュー・モード適用用ヘルパー関数
# -------------------------------------------------------------------
def apply_workspace_preset(window, view_type, sub_mode):
    """作成された新規ウィンドウのエリアに対して view_type(ui_type) と sub_mode を適用する"""
    if not window or not window.screen:
        return

    # ウィンドウ内のメインエリア（最も面積の大きいエリア）を取得
    main_area = None
    max_size = 0
    for area in window.screen.areas:
        area_size = area.width * area.height
        if area_size > max_size:
            max_size = area_size
            main_area = area

    if not main_area:
        return

    # ビュータイプ（ui_type）の適用
    if view_type and view_type != "EMPTY":
        # 表記揺れや旧識別子の変換
        target_ui_type = UI_TYPE_MAP.get(view_type, view_type)

        try:
            main_area.ui_type = target_ui_type
        except (TypeError, AttributeError) as e:
            print(f"[PTBL] Failed to set ui_type to '{target_ui_type}': {e}")

    # サブモード（Sub Mode）の条件付き切り替え
    if not sub_mode or sub_mode == "NONE":
        return

    space = main_area.spaces.active

    # 3D Viewport のオブジェクトモード切り替
    if view_type == "VIEW_3D":
        active_obj = bpy.context.active_object
        if active_obj and sub_mode in {
            "OBJECT",
            "EDIT",
            "SCULPT",
            "VERTEX_PAINT",
            "WEIGHT_PAINT",
            "TEXTURE_PAINT",
            "POSE",
        }:
            try:
                bpy.ops.object.mode_set(mode=sub_mode)
            except (RuntimeError, TypeError) as e:
                print(f"[PTBL] Could not set object mode to '{sub_mode}': {e}")

    # Outliner の表示モード切り替え
    elif view_type == "OUTLINER" and hasattr(space, "display_mode"):
        try:
            space.display_mode = sub_mode
        except (TypeError, ValueError) as e:
            print(f"[PTBL] Could not set Outliner display_mode to '{sub_mode}': {e}")

    # Image Editor のモード切り替え
    elif view_type in {"IMAGE_EDITOR", "UV"} and hasattr(space, "mode"):
        try:
            space.mode = sub_mode
        except (TypeError, ValueError) as e:
            print(f"[PTBL] Could not set Image Editor mode to '{sub_mode}': {e}")

    # File Browser の参照モード切り替え
    elif view_type in {
        "FILES",
        "FILE_BROWSER",
        "ASSETS",
        "ASSET_BROWSER",
    } and hasattr(space, "browse_mode"):
        try:
            space.browse_mode = sub_mode
        except (TypeError, ValueError) as e:
            print(f"[PTBL] Could not set File Browser browse_mode to '{sub_mode}': {e}")


# -------------------------------------------------------------------
# 汎用実行オペレーター（ID直接指定・パラメータ直接指定・UI選択に対応）
# -------------------------------------------------------------------
class PTBL_OT_ExecuteWindowLauncher(Operator):
    bl_idname = "ptbl.execute_window_launcher"
    bl_label = "Execute Window Launcher"
    bl_description = "Open a new window based on preset or custom preferences"

    # preset_id を引数として受け取れるように定義
    preset_id: StringProperty(
        name="Preset ID",
        default="",
    )

    # パラメータを直接指定する場合のプロパティ（Rust等からの呼び出し用）
    custom_view_type: StringProperty(
        name="Custom View Type",
        default="",
    )
    custom_sub_mode: StringProperty(
        name="Custom Sub Mode",
        default="",
    )

    def execute(self, context):
        package_name = _PACKAGE_NAME
        prefs = context.preferences.addons[package_name].preferences

        target_view_type = ""
        target_sub_mode = ""
        preset_name = "Custom"

        # 配置情報の初期値 (デフォルト値)
        target_x = 100
        target_y = 100
        target_width = 800
        target_height = 600

        # 引数で直接ビュータイプが指定された場合
        if self.custom_view_type:
            target_view_type = self.custom_view_type
            target_sub_mode = self.custom_sub_mode

        # preset_id が指定されている場合はIDから検索
        elif self.preset_id:
            for p in prefs.window_launcher_presets:
                if p.preset_id == self.preset_id:
                    target_view_type = p.view_type
                    target_sub_mode = p.sub_mode
                    preset_name = p.name
                    target_x = p.pos_x
                    target_y = p.pos_y
                    target_width = p.width
                    target_height = p.height
                    break

        # 指定がない場合は UI のアクティブなインデックスから取得
        else:
            presets = prefs.window_launcher_presets
            current_idx = prefs.window_launcher_preset_index
            if presets and current_idx < len(presets):
                p = presets[current_idx]
                target_view_type = p.view_type
                target_sub_mode = p.sub_mode
                preset_name = p.name
                target_x = p.pos_x
                target_y = p.pos_y
                target_width = p.width
                target_height = p.height

        if not target_view_type:
            self.report({"WARNING"}, "No valid preset or view type specified.")
            return {"CANCELLED"}

        print("\n=== [PTBL] Window Launcher Executing ===")
        print(f"Target Preset Name : {preset_name}")
        print(f"Target View Type   : {target_view_type}")
        print(f"Target Sub Mode    : {target_sub_mode}")
        print(
            f"Target Placement   : ({target_x}, {target_y}) {target_width}x{target_height}"
        )

        current_pid = os.getpid()

        # Rustへ事前状態の保存を要求 (wl_prepare)
        prepare_req = {
            "pid": current_pid,
        }
        print("Sending wl_prepare request to Rust backend...")
        res_prepare = send_request_sync("wl_prepare", prepare_req)
        if not res_prepare or res_prepare.get("status") != "ok":
            print(f"[PTBL] Warning: wl_prepare failed or timed out: {res_prepare}")

        # 新しいウィンドウを開く
        print("Opening new window...")
        bpy.ops.wm.window_new()

        # 新しく開いたウィンドウを取得（最後の要素）
        new_window = context.window_manager.windows[-1]

        # ビューおよびサブモードの適用
        apply_workspace_preset(new_window, target_view_type, target_sub_mode)

        # Rustへ差分検出と配置適用を要求 (wl_apply)
        apply_req = {
            "pid": current_pid,
            "x": target_x,
            "y": target_y,
            "width": target_width,
            "height": target_height,
        }
        print("Sending wl_apply request to Rust backend...")
        send_request_async("wl_apply", apply_req)

        print(f"New Window Configured: {new_window}")
        print("=========================================\n")

        self.report({"INFO"}, f"Opened window: {preset_name}")
        return {"FINISHED"}


# -------------------------------------------------------------------
# プリセットごとの動的オペレーター生成・登録関数
# -------------------------------------------------------------------
def update_dynamic_operators():
    """Preferencesのプリセット一覧から動的にオペレーターを生成・登録する"""

    # contextからPreferencesを安全に取得
    try:
        package_name = _PACKAGE_NAME
        addon = bpy.context.preferences.addons.get(package_name)
        if not addon:
            return 0.5
        prefs = addon.preferences
    except (AttributeError, IndexError):
        return 0.5

    if not hasattr(prefs, "window_launcher_presets"):
        return 0.5

    presets = prefs.window_launcher_presets

    # プリセットデータがまだ読み込まれていない（空の）場合はリトライ
    if len(presets) == 0:
        return 0.5

    # すでに登録済みの動的クラスを解除
    for cls in reversed(dynamic_classes):
        try:
            bpy.utils.unregister_class(cls)
        except RuntimeError:
            pass
    dynamic_classes.clear()

    # 各プリセットに対応するオペレータークラスを動的作成
    for preset in presets:
        # UUIDの先頭8文字のみを短縮IDとして使用して bl_idname の長さを抑える
        short_id = preset.preset_id.split("-")[0]
        safe_id = re.sub(r"[^a-zA-Z0-9_]", "_", short_id)

        bl_idname = f"ptbl.wl_{safe_id}"
        bl_label = f"WL: {preset.name}"

        # 実行用のアクション関数
        def create_execute(p_id):
            def execute_func(self, context):
                return bpy.ops.ptbl.execute_window_launcher(preset_id=p_id)  # pyright: ignore[reportAttributeAccessIssue] 自作ops 20261112

            return execute_func

        # type() を使用して動的に Operator クラスを構築
        cls_dict = {
            "bl_idname": bl_idname,
            "bl_label": bl_label,
            "bl_description": f"Launch window for preset '{preset.name}'",
            "execute": create_execute(preset.preset_id),
        }

        # クラス名の一意化
        cls_name = f"PTBL_OT_DynamicLaunchPreset_{safe_id}"
        dynamic_cls = type(cls_name, (Operator,), cls_dict)

        # 登録および追跡リストへ追加
        try:
            bpy.utils.register_class(dynamic_cls)
            dynamic_classes.append(dynamic_cls)
        except (RuntimeError, ValueError) as e:
            print(f"[PTBL] Failed to register dynamic operator {bl_idname}: {e}")

    print(f"[PTBL] Dynamic operators registered: {len(dynamic_classes)}")
    return None


@bpy.app.handlers.persistent
def on_load_post(dummy):
    """Blenderのファイルロード完了時に呼ばれるコールバック"""
    update_dynamic_operators()


classes = (PTBL_OT_ExecuteWindowLauncher,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    # 起動時タイマー登録
    bpy.app.timers.register(update_dynamic_operators, first_interval=0.2)

    # ファイル読み込み完了イベントハンドラ登録
    if on_load_post not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(on_load_post)


def unregister():
    # ハンドラの解除
    if on_load_post in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(on_load_post)

    for cls in reversed(dynamic_classes):
        try:
            bpy.utils.unregister_class(cls)
        except RuntimeError:
            pass
    dynamic_classes.clear()

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
