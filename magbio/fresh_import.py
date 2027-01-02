"""Load the app's own modules: fresh after an update, and safe with several visitors.

Design rule: after a push, Streamlit kept old copies of the app's own modules in
memory, which caused an ImportError until a manual reboot. Dropping them on every
run fixed that, but two visitors at the same moment could then delete a module
while the other one was importing it (KeyError, the page did not load: 192 errors
in 900 simultaneous loads in a test). So the modules are now dropped only when a
file of the package has changed, and only one visitor loads at a time.
"""
from __future__ import annotations

import importlib
import sys
import threading
from pathlib import Path

PACKAGE = "magbio"
_lock = threading.RLock()
_seen: tuple | None = None


def _signature() -> tuple:
    return tuple(
        (p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in sorted(Path(__file__).parent.glob("*.py"))
    )


def load(*names: str) -> list:
    """Return the named modules of the package, reloaded only if the code changed."""
    global _seen
    with _lock:
        now = _signature()
        if now != _seen:
            for m in [m for m in list(sys.modules) if m.startswith(PACKAGE + ".") and m != __name__]:
                del sys.modules[m]
            pkg = sys.modules.get(PACKAGE)
            if pkg is not None:
                importlib.reload(pkg)  # picks up a new __version__
            _seen = now
        return [importlib.import_module(f"{PACKAGE}.{n}") for n in names]
