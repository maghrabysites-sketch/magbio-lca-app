import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pytest

from magbio import engine, fresh_import, sources, storage


def test_every_statement_has_source_and_label():
    ga = sources.ga_summary()
    for s in ga["statements"]:
        assert s["source"] in ga["sources"], s["id"]
        assert s["ref"], s["id"]
        label = sources.verification_label(s)
        if not s["verified"]:
            assert label.startswith("UNVERIFIED")


def test_nothing_verified_without_ga_page():
    for s in sources.ga_summary()["statements"]:
        if s["verified"]:
            assert s["ga_page"], f"{s['id']} verified without a GA page"


def test_open_issues_unique_and_complete():
    rows = sources.open_issues()
    ids = [r["id"] for r in rows]
    assert ids and len(ids) == len(set(ids))
    for r in rows:
        assert r["owner"] and r["status"] and r["source"], r["id"]


def test_decision_status_values():
    d = sources.decisions()
    for x in d["decisions"]:
        assert x["status"] in d["status_values"], x["id"]


def test_engine_matches_hand_calculation():
    model = {
        "status": "ILLUSTRATIVE",
        "functional_unit": {"product": "x", "amount": 2.0},
        "products": [{"id": "x"}, {"id": "e"}],
        "processes": [{"id": "PX", "output": "x"}, {"id": "PE", "output": "e"}],
        "technosphere": [{"product": "e", "process": "PX", "amount": 3.0}],
        "elementary_flows": [{"id": "co2"}],
        "biosphere": [{"flow": "co2", "process": "PE", "amount": 0.5}],
    }
    factors = [{"category": "GWP", "unit": "kg", "flow": "co2", "factor": "1", "status": "PLACEHOLDER"}]
    r = engine.calculate(model, factors)
    # 2 x -> 6 kWh -> 3 kg CO2
    assert r.scaling["PE"] == pytest.approx(6.0)
    assert r.impacts["GWP"] == pytest.approx(3.0)
    assert sum(r.contributions["GWP"].values()) == pytest.approx(3.0)
    assert not r.reportable


def test_engine_runs_on_shipped_model_and_is_not_reportable():
    r = engine.calculate(sources.system_model(), sources.factors())
    assert all(np.isfinite(v) for v in r.impacts.values())
    assert not r.reportable  # placeholders must never look reportable


def test_data_entry_locked_without_persistent_db():
    ok, reasons = storage.data_entry_allowed({}, ga_verified=True)
    assert not ok and reasons


def test_data_entry_locked_without_ga():
    ok, _ = storage.data_entry_allowed({"database": {"url": "postgresql://x"}}, ga_verified=False)
    assert not ok


def test_data_entry_open_with_db_and_ga():
    ok, reasons = storage.data_entry_allowed({"database": {"url": "postgresql://x"}}, ga_verified=True)
    assert ok and not reasons


def test_fresh_import_reloads_only_after_a_change():
    fresh_import._seen = None  # as if the code had just changed
    (eng1,) = fresh_import.load("engine")
    (eng2,) = fresh_import.load("engine")
    assert eng1 is eng2  # no change on disk: same module, nothing dropped
    fresh_import._seen = None
    (eng3,) = fresh_import.load("engine")
    assert eng3 is not eng1 and "magbio.engine" in sys.modules


def test_many_visitors_at_once_during_an_update():
    """Regression: a module dropped by one visitor while another one imports it (KeyError)."""
    import threading

    errors = []

    def visit():
        for i in range(75):
            try:
                if i % 7 == 0:
                    fresh_import._seen = None  # as if the code had just changed
                src, tr = fresh_import.load("sources", "trust")
                ga = src.ga_summary()
                tr.summary(tr.collect(ga, src.decisions(), src.system_model(), src.factors()))
            except Exception as e:  # noqa: BLE001
                errors.append(repr(e))

    ts = [threading.Thread(target=visit) for _ in range(12)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert not errors, errors[:3]


def test_no_sites_or_green_mem_content():
    data = Path(__file__).resolve().parent.parent / "data"
    # no other project's data or branding
    for p in data.iterdir():
        if p.name == "open_issues.csv":
            assert "sinnovations" not in p.read_text(encoding="utf-8").lower()
            continue
        text = p.read_text(encoding="utf-8").lower()
        assert "green-mem" not in text and "sinnovations" not in text, p.name


def test_signed_out_visitors_see_only_look_only_pages():
    from streamlit.testing.v1 import AppTest

    app = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"
    _, sec = _secrets_for([("admin1", "admin")])
    at = AppTest.from_file(str(app), default_timeout=60)
    at.secrets["access"] = sec["access"]
    at.run()
    assert not at.exception
    labels = [t.label for t in at.tabs]
    assert len(labels) == 5
    for hidden in ("WP4 scope", "Data entry", "Decisions", "Open issues", "Sources"):
        assert not any(hidden in l for l in labels), hidden
    assert len(at.sidebar.text_input) == 2  # partner sign-in stays available


def test_trust_levels_never_overstate():
    from magbio import trust

    ga = sources.ga_summary()
    for s in ga["statements"]:
        lvl = trust.statement_level(s)
        if not (s["verified"] and s["ga_page"]):
            assert lvl != "verified", s["id"]
    levels = trust.collect(ga, sources.decisions(), sources.system_model(), sources.factors())
    summ = trust.summary(levels)
    assert 0 <= summ["index"] < 100
    assert summ["counts"]["verified"] == 0


def test_visuals_label_fu_and_boundary_as_proposed():
    from magbio import visuals

    fu = visuals.fu_3d_html("Proposed: 1 g <test>", "Proposal, not agreed")
    assert "Proposal, not agreed" in fu and "&lt;test&gt;" in fu and "not to scale" in fu
    loop = visuals.boundary_loop_html(["A", "B", "C"], "1 FU")
    assert "proposed" in loop.lower() and "repeatCount=\"indefinite\"" in loop
    assert "not agreed" in loop


def _secrets_for(users):
    from magbio import auth
    pepper = "testpepper"
    codes = {u: auth.generate_code() for u, _ in users}
    recs = {u: {"name": u.title(), "org": "EFB" if r == "admin" else "PARTNER", "role": r,
                "hash": auth.hash_code(u, codes[u], pepper)} for u, r in users}
    return codes, {"access": {"pepper": pepper, "users": recs}}


def test_auth_per_person():
    from magbio import auth

    codes, sec = _secrets_for([("admin2", "admin"), ("partner1", "partner")])
    assert auth.verify("Admin2", codes["admin2"].lower(), sec)["role"] == "admin"
    assert auth.verify("partner1", codes["partner1"], sec)["role"] == "partner"
    assert auth.verify("partner1", codes["admin2"], sec) is None  # codes are personal
    assert auth.verify("admin2", "", sec) is None
    assert auth.verify("nobody", codes["admin2"], sec) is None
    assert auth.verify("admin2", codes["admin2"], {}) is None
    assert codes["admin2"] not in str(sec)  # only hashes are stored


def test_app_signed_in_views():
    from streamlit.testing.v1 import AppTest

    app = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"
    for user, role in (("partner1", "partner"), ("admin3", "admin")):
        codes, sec = _secrets_for([(user, role)])
        at = AppTest.from_file(str(app), default_timeout=60)
        at.secrets["access"] = sec["access"]
        at.run()
        at.text_input[0].input(user)
        at.text_input[1].input(codes[user])
        at.button[0].click().run()
        labels = [t.label for t in at.tabs]
        assert not at.exception, at.exception
        assert any("Data entry" in l for l in labels)
        assert any("Functional unit" in l for l in labels)
        assert any("Open issues" in l for l in labels) == (role == "admin")


def test_override_replaces_sample_data():
    import json
    sources.set_override({"open_issues": "id,area,issue,why,owner,status,source\nOI-99,a,b,c,d,Open,e\n",
                          "ga_summary": json.dumps(sources.ga_summary())})
    try:
        assert sources.using_project_data()
        assert sources.open_issues()[0]["id"] == "OI-99"
    finally:
        sources.set_override(None)
    assert not sources.using_project_data()


def test_code_picked_out_of_pasted_line():
    from magbio import auth
    pep = "p"; code = auth.generate_code()
    sec = {"access": {"pepper": pep, "users": {"ann": {"name": "Ann", "org": "EFB", "role": "admin", "hash": auth.hash_code("ann", code, pep)}}}}
    assert len(code) == 6 and code.isdigit()
    assert auth.verify("Ann", f"Code: {code} ", sec)
    assert auth.verify("ann", code, sec)
    wrong = "000000" if code != "000000" else "111111"
    assert not auth.verify("ann", wrong, sec)


def test_viewer_sees_no_wp4_scope_or_data_entry():
    src = open("app/streamlit_app.py").read()
    assert 'is_viewer = role in ("viewer", "public")' in src
    assert "names = public_tabs + [protected_tabs[1]]" in src
    assert "stElementToolbar" in src  # table download buttons hidden for viewers
