"""Matrix LCA engine: h = C . B . A^-1 . f

The engine reads the same system model the app displays, so the model and
the results cannot drift apart. Results inherit the
weakest status of their inputs: any placeholder factor or illustrative
model makes the whole result non-reportable.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Result:
    scaling: dict[str, float]          # s = A^-1 f, per process
    inventory: dict[str, float]        # g = B s, per elementary flow
    impacts: dict[str, float]          # h = C g, per category
    units: dict[str, str]
    contributions: dict[str, dict[str, float]]  # category -> process -> value
    reportable: bool
    reasons: list[str]


def build_matrices(model: dict):
    products = [p["id"] for p in model["products"]]
    processes = [p["id"] for p in model["processes"]]
    flows = [f["id"] for f in model["elementary_flows"]]
    pi = {p: i for i, p in enumerate(products)}
    qi = {q: j for j, q in enumerate(processes)}
    fi = {f: k for k, f in enumerate(flows)}

    A = np.zeros((len(products), len(processes)))
    for proc in model["processes"]:
        A[pi[proc["output"]], qi[proc["id"]]] += 1.0
    for e in model["technosphere"]:
        A[pi[e["product"]], qi[e["process"]]] -= float(e["amount"])

    B = np.zeros((len(flows), len(processes)))
    for e in model["biosphere"]:
        B[fi[e["flow"]], qi[e["process"]]] += float(e["amount"])
    return products, processes, flows, A, B


def characterisation(factor_rows: list[dict], flows: list[str]):
    cats = sorted({r["category"] for r in factor_rows})
    units = {r["category"]: r["unit"] for r in factor_rows}
    C = np.zeros((len(cats), len(flows)))
    fi = {f: k for k, f in enumerate(flows)}
    for r in factor_rows:
        if r["flow"] in fi:
            C[cats.index(r["category"]), fi[r["flow"]]] = float(r["factor"])
    return cats, units, C


def calculate(model: dict, factor_rows: list[dict]) -> Result:
    products, processes, flows, A, B = build_matrices(model)
    if np.linalg.matrix_rank(A) < A.shape[0]:
        raise ValueError("Technosphere matrix A is singular: check that every product has exactly one producing process.")
    fu = model["functional_unit"]
    f = np.zeros(len(products))
    f[products.index(fu["product"])] = float(fu["amount"])

    s = np.linalg.solve(A, f)
    g = B @ s
    cats, units, C = characterisation(factor_rows, flows)
    h = C @ g
    contrib = {c: dict(zip(processes, (C[i] @ (B * s)).tolist())) for i, c in enumerate(cats)}

    reasons = []
    if model.get("status", "").upper() != "VERIFIED":
        reasons.append(f"System model status is {model.get('status', 'unknown')}.")
    if any(r["status"].upper() != "VERIFIED" for r in factor_rows):
        reasons.append("Characterisation factors are placeholders.")

    return Result(
        scaling=dict(zip(processes, s.tolist())),
        inventory=dict(zip(flows, g.tolist())),
        impacts=dict(zip(cats, h.tolist())),
        units=units,
        contributions=contrib,
        reportable=not reasons,
        reasons=reasons,
    )
