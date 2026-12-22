"""Always load the latest code after an update.

Design rule: after a push, Streamlit kept old copies of the app's own
modules in memory, which caused an ImportError until a manual reboot.
Dropping our own modules from the cache at the start of each run makes the
next import read the files on disk.
"""
from __future__ import annotations

import sys

PACKAGE = "magbio"


def purge(package: str = PACKAGE) -> list[str]:
    names = [n for n in list(sys.modules) if n == package or n.startswith(package + ".")]
    for n in names:
        del sys.modules[n]
    return names
