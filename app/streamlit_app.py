"""MagBIO LCA Hub (EFB) - Streamlit app.

The whole app is behind sign-in (one username and code per person).
EFB team accounts (admin) also see decisions, open issues and sources.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Load the latest code on every run (avoids stale-module import errors after updates).
from magbio.fresh_import import purge  # noqa: E402

purge()

import pandas as pd  # noqa: E402
import time

import streamlit as st  # noqa: E402

import magbio  # noqa: E402
from magbio import auth, engine, sources, storage, style, trust, visuals  # noqa: E402

st.set_page_config(page_title="MagBIO LCA Hub | EFB", page_icon=":material/biotech:", layout="wide", initial_sidebar_state="collapsed")
st.markdown(style.CSS, unsafe_allow_html=True)

try:
    _sec_data = dict(st.secrets["data"]) if "data" in st.secrets else None
except Exception:
    _sec_data = None
sources.set_override(_sec_data)

ga = sources.ga_summary()
dec = sources.decisions()
issues = sources.open_issues()
model = sources.system_model()
factors = sources.factors()
ga_verified = bool(ga["source_status"]["signed_ga_checked"])
levels = trust.collect(ga, dec, model, factors)
tsum = trust.summary(levels)

try:
    secrets = {k: (dict(v) if hasattr(v, "keys") else v) for k, v in st.secrets.items()}
    if "access" in secrets:
        secrets["access"] = {k: (dict(v) if hasattr(v, "keys") else v) for k, v in secrets["access"].items()}
except Exception:
    secrets = {}

# ---------- sign-in: the whole app is behind it ----------
ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("fails", 0)

if not ss.user:
    @st.cache_resource
    def _lock_book() -> dict:
        """Wrong tries per name, shared by all visitors of this server."""
        return {}

    st.markdown(style.LOGIN_CSS, unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.25, 1])
    with mid:
        st.markdown(
            '<div class="login-head">'
            '<div class="login-badge"><span class="material-symbols-rounded">biotech</span></div>'
            "<h1>MagBIO LCA Hub</h1>"
            "<p>Life cycle sustainability of magnetobot biomanufacturing<br>"
            "Work Package 4 · Europe for Business (EFB)</p></div>",
            unsafe_allow_html=True,
        )
        if not auth.configured(secrets):
            st.error("Sign-in is not configured on this server yet.")
        else:
            with st.form("signin", border=False):
                username = st.text_input("Name", placeholder="your first name, e.g. maghraby")
                code = st.text_input("Code", type="password", placeholder="6 digits", max_chars=40)
                submitted = st.form_submit_button("Sign in", type="primary", width="stretch")
                if submitted:
                    key = (username or "").strip().lower()
                    book = _lock_book()
                    fails, until = book.get(key, (0, 0.0))
                    now = time.time()
                    if until > now:
                        st.error(f"Too many wrong tries for this name. Try again in {int((until - now) // 60) + 1} min.")
                    else:
                        user = auth.verify(username, code, secrets)
                        if user:
                            book.pop(key, None)
                            ss.user = user
                            st.rerun()
                        else:
                            fails += 1
                            lock = now + auth.LOCK_MINUTES * 60 if fails >= auth.MAX_FAILS else 0.0
                            book[key] = (0 if lock else fails, lock)
                            st.error("Name or code not recognised. Name: your first name in small letters. Code: your 6 digits.")
        st.markdown(
            '<div class="login-foot"><span class="material-symbols-rounded">shield_lock</span> '
            "Restricted to the MagBIO project team. Accounts are issued by EFB. Project data are "
            "confidential.<br><small>Horizon Europe MSCA · grant 101299576</small></div>",
            unsafe_allow_html=True,
        )
    st.stop()

with st.sidebar:
    u = ss.user
    st.markdown(f"### :material/person: {u['name']}")
    st.caption(f"{u['org']} · {'EFB team' if u['role'] == 'admin' else ('guest viewer' if u['role'] == 'viewer' else 'partner')}")
    if st.button("Sign out"):
        ss.user = None
        st.rerun()
    st.markdown("---")
    st.caption(f"App v{magbio.__version__} · Europe for Business (EFB)")

if not sources.using_project_data():
    st.warning("SAMPLE DATA: the project's confidential data are not configured on this server, so example content is shown.")

signed_in = True
is_admin = ss.user["role"] == "admin"
# viewer: look-only guest account (no WP4 scope, no data entry, no downloads)
is_viewer = ss.user["role"] == "viewer"

# ---------- header ----------
st.title("MagBIO LCA Hub")
st.markdown(
    "**Life cycle sustainability of magnetobot biomanufacturing** · Work Package 4 · "
    "Horizon Europe MSCA, grant 101299576 · hosted by Europe for Business (EFB)"
)

public_tabs = [
    ":material/dashboard: Overview",
    ":material/view_in_ar: Functional unit and boundary",
    ":material/verified_user: Method and trust",
]
DEC_TAB = ":material/gavel: Decisions"
protected_tabs = [
    ":material/description: WP4 scope",
    ":material/hub: System model and results",
    ":material/edit_note: Data entry",
]
# EFB team only: internal decisions, open issues and sources
admin_tabs = [DEC_TAB, ":material/report: Open issues", ":material/menu_book: Sources"]
if is_viewer:
    names = public_tabs + [protected_tabs[1]]
    st.markdown('<style>[data-testid="stElementToolbar"]{display:none !important}</style>', unsafe_allow_html=True)
else:
    names = public_tabs + (protected_tabs if signed_in else []) + (admin_tabs if is_admin else [])
tabs = dict(zip(names, st.tabs(names)))

# ---------- overview pages ----------
with tabs[public_tabs[0]]:
    st.markdown(
        '<div class="acrylic">'
        "<h3>What this hub does</h3>"
        "<p>MagBIO develops magnetotactic bacteria as living, magnetically steered carriers for therapy (magnetobots). "
        "This hub supports the project's life cycle work: an environmental life cycle assessment (LCA) of "
        "biomanufacturing and functionalisation, a social assessment and life cycle costing, and a Safe and "
        "Sustainable by Design (SSbD) review in five steps.</p>"
        "<p>It collects laboratory data from the partners, checks it against ISO 14040/14044, and reports "
        "progress openly, including how far each statement can be trusted.</p></div>",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Scale assessed", "Under review", help="The lab-scale working decision is being reviewed against the Grant Agreement.")
    c2.metric("Methods", "ISO 14040/44 · UNEP S-LCA · SSbD")
    c3.metric("Trust index", f"{tsum['index']} / 100", help="See 'Method and trust'.")
    st.info(
        "Status: set-up phase. The functional unit and system boundary are proposals under discussion with the "
        "partners. No results are published yet."
    )

with tabs[public_tabs[1]]:
    st.subheader("Functional unit and system boundary")
    st.warning(
        "Both drawings show the current proposals. The functional unit and boundary will be fixed with the "
        "project partners before any data are assessed."
    )
    st.iframe(
        visuals.fu_3d_html(
            "Proposed: 1 g of viable, correctly loaded magnetobots (magnetotactic bacteria with a magnetosome "
            "chain and attached cargo). Alternatives under review: 1 g dry biomass, 1 dose, 1 kg purified magnetosomes.",
            trust.LEVELS["proposal"]["label"],
        ),
        height=470,
    )
    st.iframe(
        visuals.boundary_loop_html([p["name"] for p in model["processes"] if p["tier"] == "T1"], "1 FU at lab gate"),
        height=410,
    )

with tabs[public_tabs[2]]:
    st.subheader("Method and trust")
    st.markdown(
        f"**Trust index: {tsum['index']} / 100.** It rises only when a statement is matched to a page of the signed "
        "Grant Agreement, or a choice is approved by the partners."
    )
    st.progress(tsum["index"] / 100)
    cols = st.columns(len(trust.LEVELS))
    for col, (k, lv) in zip(cols, trust.LEVELS.items()):
        col.markdown(trust.badge(k), unsafe_allow_html=True)
        col.metric(lv["label"], tsum["counts"][k], label_visibility="collapsed")
    st.markdown(
        "**Rules this hub follows**\n"
        "- Nothing is shown as verified without a page of the signed Grant Agreement.\n"
        "- Results built on placeholder factors or illustrative models are marked *not reportable*.\n"
        "- Laboratory, pilot and industrial results are never mixed.\n"
        "- Every result states its unit, functional unit and system boundary.\n"
        "- Partner data go only into a persistent database, and each partner sees only its own data.\n"
        "- Licensed database values are never shown to partners.\n"
        "- Environmental claims are checked against EU rules on green claims (Directive (EU) 2024/825) before publication.\n\n"
        "**Standards:** ISO 14040/14044 (LCA); UNEP 2020 Guidelines for Social LCA; the five-step SSbD approach."
    )

# ---------- project pages ----------
if signed_in:
    if protected_tabs[0] in tabs:
        with tabs[protected_tabs[0]]:
            st.subheader("WP4 as summarised from the Grant Agreement")
            body = "".join(
                f"<tr><td>{s['id']}</td><td>{s['group']}</td><td>{s['text']}</td><td>{s['partners']}</td>"
                f"<td>{s['months']} {s['dates']}</td><td>{trust.badge(trust.statement_level(s))}<br>"
                f"<small>{s['source']}, {s['ref']}</small></td></tr>"
                for s in ga["statements"]
            )
            st.markdown(
                '<div class="acrylic"><table class="trust-table"><tr><th>ID</th><th>Type</th><th>Statement</th>'
                f'<th>Partners</th><th>When</th><th>Trust and source</th></tr>{body}</table></div>',
                unsafe_allow_html=True,
            )
            st.caption(ga["source_status"]["note"])

    if is_admin:
        with tabs[DEC_TAB]:
            st.subheader("Decisions register")
            st.caption("Nothing counts until it is signed. Status: open, proposed, signed by EFB, approved by partners.")
            body = "".join(
                f"<tr><td>{d['id']}</td><td>{d['topic']}</td><td>{d['text']}</td><td>{d['basis']}</td>"
                f"<td>{d['owner']}</td><td>{trust.badge(trust.decision_level(d))}<br><small>{d['status']}</small></td>"
                f"<td>{d['conflict']}</td></tr>"
                for d in dec["decisions"]
            )
            st.markdown(
                '<div class="acrylic"><table class="trust-table"><tr><th>ID</th><th>Topic</th><th>Decision</th>'
                f'<th>Basis</th><th>Owner</th><th>Trust</th><th>Conflict</th></tr>{body}</table></div>',
                unsafe_allow_html=True,
            )

    if protected_tabs[1] in tabs:
        with tabs[protected_tabs[1]]:
            st.subheader("Lab process chain and calculation")
            st.error(f"{model['status']}: {model['note']}")
            st.markdown(f"**Functional unit:** {model['functional_unit']['text']}")
            st.dataframe(pd.DataFrame(model["processes"]), hide_index=True, width="stretch")
            res = engine.calculate(model, factors)
            st.markdown("**Result** (h = C · B · A⁻¹ · f)")
            for cat, val in res.impacts.items():
                st.metric(cat, f"{val:.4g} {res.units[cat]} per FU")
            if not res.reportable:
                st.warning("Not reportable: " + " ".join(res.reasons))
            st.markdown("Contribution by process")
            st.dataframe(pd.DataFrame(res.contributions).round(5), width="stretch")

    if protected_tabs[2] in tabs:
        with tabs[protected_tabs[2]]:
            st.subheader("Partner data entry and download")
            ok, reasons = storage.data_entry_allowed(secrets, ga_verified)
            if ok:
                st.success("Data entry is open.")
            else:
                st.info("Data entry is locked until:")
                for r in reasons:
                    st.markdown(f"- {r}")
            st.caption("D4.2 inventory data are Sensitive: each partner will see and download only its own data.")

if is_admin:
    with tabs[admin_tabs[1]]:
        st.subheader("Open issues")
        df = pd.DataFrame(issues)
        area = st.selectbox("Area", ["All"] + sorted(df["area"].unique().tolist()))
        if area != "All":
            df = df[df["area"] == area]
        st.dataframe(df, hide_index=True, width="stretch")

    with tabs[admin_tabs[2]]:
        st.subheader("Sources")
        for k, v in ga["sources"].items():
            st.markdown(f"- **{k}**: {v}")
