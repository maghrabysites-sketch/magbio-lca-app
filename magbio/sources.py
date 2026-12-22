"""Load the reference data that the app shows. Every fact keeps its source."""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# Confidential project data are not stored in the public code repository.
# On the server they come from private Secrets ([data] table) and override
# the sample files in data/.
_OVERRIDE: dict[str, str] = {}
KEYS = {"ga_summary.json": "ga_summary", "decisions.json": "decisions", "open_issues.csv": "open_issues"}


def set_override(data: dict | None) -> None:
    _OVERRIDE.clear()
    for fname, key in KEYS.items():
        if data and data.get(key):
            _OVERRIDE[fname] = str(data[key])


def using_project_data() -> bool:
    return bool(_OVERRIDE)


def _text(name: str) -> str:
    if name in _OVERRIDE:
        return _OVERRIDE[name]
    return (DATA / name).read_text(encoding="utf-8")


def load_json(name: str) -> dict:
    return json.loads(_text(name))


def load_csv(name: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(_text(name))))


def ga_summary() -> dict:
    return load_json("ga_summary.json")


def decisions() -> dict:
    return load_json("decisions.json")


def open_issues() -> list[dict]:
    return load_csv("open_issues.csv")


def system_model() -> dict:
    return load_json("system_model.json")


def factors() -> list[dict]:
    return load_csv("factors.csv")


def verification_label(statement: dict) -> str:
    """Plain label shown next to each GA statement."""
    if statement.get("verified") and statement.get("ga_page"):
        return f"Verified, GA p. {statement['ga_page']}"
    return f"UNVERIFIED ({statement['source']}, {statement['ref']})"
