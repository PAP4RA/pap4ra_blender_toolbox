# type: ignore
# src_python/operators/window_launcher.py

import re

import bpy
from bpy.props import StringProperty
from bpy.types import Operator

# 動的生成したクラスを追跡・保持するリスト
dynamic_classes = []


# -------------------------------------------------------------------
# ビュー・モード適用用ヘルパー関数
# -------------------------------------------------------------------
def apply_workspace_preset(window, view_type, sub_mode):
    """作成された新規ウィンドウのエリアに対して view_type と sub_mode を適用する"""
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

    # 1. ビュータイプ（Space Type）の切り替え
    if view_type and view_type != "EMPTY":
        try:
            main_area.ui_type = view_type
        except Exception as e:
            print(f"[PBT] Failed to set ui_type to '{view_type}': {e}")

    # 2. サブモード（Sub Mode）の切り替え
    if not sub_mode or sub_mode == "NONE":
        return

    space = main_area.spaces.active

    # --- 3D Viewport のオブジェクトモード切り替え ---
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
            except Exception as e:
                print(f"[PBT] Could not set object mode to '{sub_mode}': {e}")

    # --- Outliner の表示モード切り替え ---
    elif view_type == "OUTLINER" and hasattr(space, "display_mode"):
        try:
            space.display_mode = sub_mode
        except Exception as e:
            print(f"[PBT] Could not set Outliner display_mode to '{sub_mode}': {e}")

    # --- Node Editor のツリータイプ切り替え ---
    elif view_type == "NODE_EDITOR" and hasattr(space, "tree_type"):
        try:
            space.tree_type = sub_mode
        except Exception as e:
            print(f"[PBT] Could not set Node Editor tree_type to '{sub_mode}': {e}")

    # --- Image Editor のモード切り替え ---
    elif view_type == "IMAGE_EDITOR" and hasattr(space, "mode"):
        try:
            space.mode = sub_mode
        except Exception as e:
            print(f"[PBT] Could not set Image Editor mode to '{sub_mode}': {e}")

    # --- File Browser のモード切り替え ---
    elif view_type == "FILE_BROWSER" and hasattr(space, "browse_mode"):
        try:
            space.browse_mode = sub_mode
        except Exception as e:
            print(f"[PBT] Could not set File Browser browse_mode to '{sub_mode}': {e}")


# -------------------------------------------------------------------
# 汎用実行オペレーター（ID直接指定・パラメータ直接指定・UI選択に対応）
# -------------------------------------------------------------------
class PBT_OT_ExecuteWindowLauncher(Operator):
    bl_idname = "pbt.execute_window_launcher"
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
        package_name = __package__.rsplit(".", 1)[0]
        prefs = context.preferences.addons[package_name].preferences

        target_view_type = ""
        target_sub_mode = ""
        preset_name = "Custom"

        # 1. 引数で直接ビュータイプが指定された場合
        if self.custom_view_type:
            target_view_type = self.custom_view_type
            target_sub_mode = self.custom_sub_mode

        # 2. preset_id が指定されている場合はIDから検索
        elif self.preset_id:
            for p in prefs.window_launcher_presets:
                if p.preset_id == self.preset_id:
                    target_view_type = p.view_type
                    target_sub_mode = p.sub_mode
                    preset_name = p.name
                    break

        # 3. 指定がない場合は UI のアクティブなインデックスから取得
        else:
            presets = prefs.window_launcher_presets
            current_idx = prefs.window_launcher_preset_index
            if presets and current_idx < len(presets):
                p = presets[current_idx]
                target_view_type = p.view_type
                target_sub_mode = p.sub_mode
                preset_name = p.name

        if not target_view_type:
            self.report({"WARNING"}, "No valid preset or view type specified.")
            return {"CANCELLED"}

        print("\n=== [PBT] Window Launcher Executing ===")
        print(f"Target Preset Name : {preset_name}")
        print(f"Target View Type   : {target_view_type}")
        print(f"Target Sub Mode    : {target_sub_mode}")

        # 新しいウィンドウを開く
        print("Opening new window...")
        bpy.ops.wm.window_new()

        # 新しく開いたウィンドウを取得（最後の要素）
        new_window = context.window_manager.windows[-1]

        # ビューおよびサブモードの適用
        apply_workspace_preset(new_window, target_view_type, target_sub_mode)

        print(f"New Window Configured: {new_window}")
        print("=========================================\n")

        self.report({"INFO"}, f"Opened window: {preset_name}")
        return {"FINISHED"}


# -------------------------------------------------------------------
# プリセットごとの動的オペレーター生成・登録関数
# -------------------------------------------------------------------
def update_dynamic_operators():
    """Preferencesのプリセット一覧から動的にオペレーターを生成・登録する"""
    global dynamic_classes

    # すでに登録済みの動的クラスを解除
    for cls in reversed(dynamic_classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
    dynamic_classes.clear()

    # contextからPreferencesを取得
    try:
        package_name = __package__.rsplit(".", 1)[0]
        prefs = bpy.context.preferences.addons[package_name].preferences
    except (AttributeError, KeyError):
        return

    # 各プリセットに対応するオペレータークラスを動的作成
    for preset in prefs.window_launcher_presets:
        # UUIDの先頭8文字のみを短縮IDとして使用して bl_idname の長さを抑える
        short_id = preset.preset_id.split("-")[0]
        safe_id = re.sub(r"[^a-zA-Z0-9_]", "_", short_id)

        bl_idname = f"pbt.wl_{safe_id}"
        bl_label = f"WL: {preset.name}"

        # 実行用のアクション関数
        def create_execute(p_id):
            def execute_func(self, context):
                return bpy.ops.pbt.execute_window_launcher(preset_id=p_id)

            return execute_func

        # type() を使用して動的に Operator クラスを構築
        cls_dict = {
            "bl_idname": bl_idname,
            "bl_label": bl_label,
            "bl_description": f"Launch window for preset '{preset.name}'",
            "execute": create_execute(preset.preset_id),
        }

        # クラス名の一意化
        cls_name = f"PBT_OT_DynamicLaunchPreset_{safe_id}"
        dynamic_cls = type(cls_name, (Operator,), cls_dict)

        # 登録および追跡リストへ追加
        try:
            bpy.utils.register_class(dynamic_cls)
            dynamic_classes.append(dynamic_cls)
        except Exception as e:
            print(f"[PBT] Failed to register dynamic operator {bl_idname}: {e}")


classes = (PBT_OT_ExecuteWindowLauncher,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    # アプリ起動完了後に動的クラスを初回生成するタイマー登録
    bpy.app.timers.register(update_dynamic_operators, first_interval=0.1)


def unregister():
    global dynamic_classes
    for cls in reversed(dynamic_classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
    dynamic_classes.clear()

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
