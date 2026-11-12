# src/__init__.py

import importlib
import sys

for name, module in list(sys.modules.items()):
    if name.startswith(__name__ + "."):
        importlib.reload(module)

from . import ipc, logger, operators, preferences

logger.setup()

modules = (ipc, operators, preferences)


def register():
    for module in modules:
        module.register()


def unregister():
    for module in reversed(modules):
        module.unregister()
