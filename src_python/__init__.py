# src_python\__init__.py

import importlib
import sys

for name, module in list(sys.modules.items()):
    if name.startswith(__name__ + "."):
        importlib.reload(module)

from . import ipc, operators, preferences, test1, test2, test3

modules = (ipc, operators, preferences, test1, test2, test3)


def register():
    for module in modules:
        module.register()


def unregister():
    for module in reversed(modules):
        module.unregister()
