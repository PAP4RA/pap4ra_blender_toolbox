# src/state.py

"""実行時状態の置き場。

ここに置くのは、複数のモジュールから参照される実行時の状態だけとする。
設定値そのものの正は AddonPreferences のプロパティ側にあり、ここには
その写しや作業用の状態だけを置く。定数は置かない。

読み書きは必ずモジュール属性として行うこと（値を直接 import しない）。
値はいずれもメモリ上だけのもので、起動ごとに初期値から始まる。
"""

# コンソールログ表示フラグ（PTBLPreferences.ipc_console_log の写し）
# 書き手: preferences/console_log_prefs（登録時の初期同期と update コールバック）
# 読み手: ipc（リーダースレッドから bpy に触れないための置き場）
# 初期値はプロパティの default と一致させること（同期前の読み手を黙らせる値）
ipc_console_log_flag: bool = False
