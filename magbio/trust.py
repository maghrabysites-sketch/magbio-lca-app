"""Trust levels: how far each fact in the app can be relied on.

Every fact shows where it comes from and how far it is checked. Nothing is
shown as stronger than its source.
"""
from __future__ import annotations

LEVELS = {
    "verified": {"label": "Verified in signed GA", "score": 1.0, "color": "#1E7B45"},
    "secondary": {"label": "GA summary (secondary source)", "score": 0.6, "color": "#B7791F"},
    "decision": {"label": "Team decision (internal)", "score": 0.5, "color": "#2B6CB0"},
    "proposal": {"label": "Proposal, not agreed", "score": 0.3, "color": "#C05621"},
    "placeholder": {"label": "Placeholder / illustrative", "score": 0.0, "color": "#9B2C2C"},
}


def statement_level(s: dict) -> str:
    if s.get("verified") and s.get("ga_page"):
        return "verified"
    if s.get("source") == "GA-S":
        return "secondary"
    return "proposal"


def decision_level(d: dict) -> str:
    if d["status"] in ("signed_efb", "approved_partners"):
        return "decision"
    return "proposal"


def badge(level: str) -> str:
    lv = LEVELS[level]
    return (
        f'<span style="background:{lv["color"]};color:#fff;border-radius:10px;'
        f'padding:2px 9px;font-size:0.78rem;white-space:nowrap">{lv["label"]}</span>'
    )


def summary(levels: list[str]) -> dict:
    counts = {k: levels.count(k) for k in LEVELS}
    index = sum(LEVELS[l]["score"] for l in levels) / len(levels) if levels else 0.0
    return {"counts": counts, "index": round(100 * index), "n": len(levels)}


def collect(ga: dict, decisions: dict, model: dict, factors: list[dict]) -> list[str]:
    levels = [statement_level(s) for s in ga["statements"]]
    levels += [decision_level(d) for d in decisions["decisions"]]
    levels.append("placeholder" if model.get("status") != "VERIFIED" else "verified")
    levels += ["placeholder" if f["status"].upper() != "VERIFIED" else "verified" for f in factors]
    return levels
