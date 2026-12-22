"""Where partner data is kept.

Design rule: partner data must never be written to the app server's disk and
erased at every reboot. Here, the app accepts partner data only when a
persistent database is configured. Without one, data entry stays locked,
so nothing can be lost silently.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class StorageStatus:
    persistent: bool
    backend: str
    message: str


def storage_status(secrets: dict | None) -> StorageStatus:
    db = (secrets or {}).get("database", {}) if secrets else {}
    url = db.get("url") if isinstance(db, dict) else None
    if url and url.startswith(("postgresql://", "postgres://")):
        return StorageStatus(True, "postgres", "Persistent database connected.")
    return StorageStatus(
        False,
        "none",
        "No persistent database is configured, so data entry is locked. "
        "This prevents partner data from being lost when the app restarts.",
    )


def data_entry_allowed(secrets: dict | None, ga_verified: bool) -> tuple[bool, list[str]]:
    reasons = []
    st = storage_status(secrets)
    if not st.persistent:
        reasons.append(st.message)
    if not ga_verified:
        reasons.append("The scope is not yet checked against the signed Grant Agreement (OI-01).")
    return (not reasons, reasons)
