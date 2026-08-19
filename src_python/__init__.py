import importlib
import sys

for name, module in list(sys.modules.items()):
    if name.startswith(__name__ + "."):
        importlib.reload(module)

from . import ipc, preferences

modules = (ipc, preferences)

print("debug: pap4ra_blender_toolbox")


def register():
    for module in modules:
        module.register()


def unregister():
    for module in reversed(modules):
        module.unregister()
