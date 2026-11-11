
set shell := ["pwsh", "-c"]

restart-blender:
    -Stop-Process -Name "blender" -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    blender523 -w -p 1220 1000 900 600 "{{justfile_directory()}}\testdata\test.blend"

start-blender:
    blender523 -w -p 1220 1000 900 600 "{{justfile_directory()}}\testdata\test.blend"



# Blender を終了して Rust バイナリを更新し、Blender を再起動する
# build_and_run:
#     # 起動中の Blender プロセスがあれば終了（起動していない場合のエラーは無視）
#     -Stop-Process -Name "blender" -ErrorAction SilentlyContinue
#
#     # Rust バイナリのビルド
#     cargo build --manifest-path src-rust/Cargo.toml
#
#     # 成果物を bin フォルダへ強制上書きコピー
#     cmd /c "copy /Y src-rust\target\debug\pbtd.exe src_python\bin\pbtd.exe"
#
#     # Blenderを起動
#     blender523 -w -p 1220 1000 900 600 "{{justfile_directory()}}\testdata\test.blend"