
set shell := ["pwsh", "-c"]

restart-blender:
    -Stop-Process -Name "blender" -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    blender523 -w -p 1220 1000 900 600 "{{justfile_directory()}}\testdata\test.blend"

start-blender:
    blender523 -w -p 1220 1000 900 600 "{{justfile_directory()}}\testdata\test.blend"
