# シェルとして PowerShell を指定
set shell := ["powershell", "-c"]

# デフォルトタスク（cargo test と build_and_run を実行）
default: build_and_run

# Blender を終了して Rust バイナリを更新し、Blender を再起動する
build_and_run:
    # 起動中の Blender プロセスがあれば終了（起動していない場合のエラーは無視）
    -Stop-Process -Name "blender" -ErrorAction SilentlyContinue

    # Rust バイナリのビルド
    cargo build --manifest-path src-rust/Cargo.toml

    # 成果物を bin フォルダへ強制上書きコピー
    cmd /c "copy /Y src-rust\target\debug\pbtd.exe src_python\bin\pbtd.exe"

    # Blender 5.2 を起動
    wezterm cli spawn -- blender520 -w -p 1220 1000 900 600 D:\Creation\07_DEV\Project\blender\pap4ra_blender_toolbox\dev\test_prj\debug.blend