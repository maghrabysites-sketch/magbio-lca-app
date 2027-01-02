"""MagBIO LCA Hub (EFB) - Streamlit app.

Open to everyone (Maghraby, 27 Dec 2026, until codes are decided after the January meeting).
Signed-out visitors see the same look-only pages as the guest viewer account.
Partners sign in (one username and code) for the WP4 scope and data entry.
EFB team accounts (admin) also see decisions, open issues and sources.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import time

import streamlit as st  # noqa: E402

# Load our own modules: fresh after an update, safe when several visitors load at once.
import magbio  # noqa: E402
from magbio import fresh_import  # noqa: E402

auth, engine, sources, storage, style, trust, visuals = fresh_import.load(
    "auth", "engine", "sources", "storage", "style", "trust", "visuals"
)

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

EU_EMBLEM = '<svg width="45" height="30" style="flex:none" role="img" aria-label="European Union flag" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 200"><rect width="300" height="200" fill="#003399"/><g fill="#FFCC00"><polygon points="150.00,22.22 152.49,29.90 160.57,29.90 154.04,34.64 156.53,42.32 150.00,37.58 143.47,42.32 145.96,34.64 139.43,29.90 147.51,29.90"/><polygon points="183.33,31.15 185.83,38.83 193.90,38.83 187.37,43.58 189.86,51.25 183.33,46.51 176.80,51.25 179.30,43.58 172.77,38.83 180.84,38.83"/><polygon points="207.74,55.56 210.23,63.23 218.30,63.23 211.77,67.98 214.27,75.66 207.74,70.91 201.20,75.66 203.70,67.98 197.17,63.23 205.24,63.23"/><polygon points="216.67,88.89 219.16,96.57 227.23,96.57 220.70,101.31 223.20,108.99 216.67,104.24 210.14,108.99 212.63,101.31 206.10,96.57 214.17,96.57"/><polygon points="207.74,122.22 210.23,129.90 218.30,129.90 211.77,134.64 214.27,142.32 207.74,137.58 201.20,142.32 203.70,134.64 197.17,129.90 205.24,129.90"/><polygon points="183.33,146.62 185.83,154.30 193.90,154.30 187.37,159.05 189.86,166.72 183.33,161.98 176.80,166.72 179.30,159.05 172.77,154.30 180.84,154.30"/><polygon points="150.00,155.56 152.49,163.23 160.57,163.23 154.04,167.98 156.53,175.66 150.00,170.91 143.47,175.66 145.96,167.98 139.43,163.23 147.51,163.23"/><polygon points="116.67,146.62 119.16,154.30 127.23,154.30 120.70,159.05 123.20,166.72 116.67,161.98 110.14,166.72 112.63,159.05 106.10,154.30 114.17,154.30"/><polygon points="92.26,122.22 94.76,129.90 102.83,129.90 96.30,134.64 98.80,142.32 92.26,137.58 85.73,142.32 88.23,134.64 81.70,129.90 89.77,129.90"/><polygon points="83.33,88.89 85.83,96.57 93.90,96.57 87.37,101.31 89.86,108.99 83.33,104.24 76.80,108.99 79.30,101.31 72.77,96.57 80.84,96.57"/><polygon points="92.26,55.56 94.76,63.23 102.83,63.23 96.30,67.98 98.80,75.66 92.26,70.91 85.73,75.66 88.23,67.98 81.70,63.23 89.77,63.23"/><polygon points="116.67,31.15 119.16,38.83 127.23,38.83 120.70,43.58 123.20,51.25 116.67,46.51 110.14,51.25 112.63,43.58 106.10,38.83 114.17,38.83"/></g></svg>'

if not ss.user:
    @st.cache_resource
    def _lock_book() -> dict:
        """Wrong tries per name, shared by all visitors of this server."""
        return {}

    with st.sidebar:
        st.markdown("### :material/login: Partner sign-in")
        st.caption("The app is open to everyone. Project partners sign in to see the WP4 scope and data entry.")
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
            "Accounts are issued by EFB. Project data stay behind sign-in.</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div style="display:flex;gap:10px;align-items:center;justify-content:center;margin-top:10px;'
            'font-size:12px;line-height:1.35;color:#0B2E59;text-align:left">'
            + EU_EMBLEM
            + "<div><b>Funded by the European Union</b><br>Horizon Europe MSCA · grant 101299576</div></div>",
            unsafe_allow_html=True,
        )

with st.sidebar:
  if ss.user:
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

signed_in = ss.user is not None
role = ss.user["role"] if signed_in else "public"
is_admin = role == "admin"
# viewer account and signed-out visitors: look-only (no WP4 scope, no data entry, no downloads)
is_viewer = role in ("viewer", "public")

# ---------- header ----------
HERO_ICON = '''<svg role="img" aria-label="MagBIO LCA icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#142a63"/><g transform="translate(7.0 7.0) scale(0.86)"><g class="ring"><path d="M51.3 14.0A36 36 0 0 1 85.8 53.8" fill="none" stroke="#ffffff" stroke-width="11"/><path d="M74.9 52.2L83.1 64.1L96.8 54.1z" fill="#ffffff"/><path d="M80.5 69.1A36 36 0 0 1 28.8 79.1" fill="none" stroke="#6fd08a" stroke-width="11"/><path d="M35.7 70.5L21.2 71.7L23.0 88.5z" fill="#6fd08a"/><path d="M18.2 66.9A36 36 0 0 1 35.4 17.1" fill="none" stroke="#f2bd1d" stroke-width="11"/><path d="M39.4 27.3L45.6 14.3L30.1 7.4z" fill="#f2bd1d"/></g><text x="48" y="51" text-anchor="middle" font-family="Liberation Sans,Arial,Helvetica,sans-serif" font-weight="700" font-size="18" fill="#fff">LCA</text><text x="48" y="64.5" text-anchor="middle" font-family="Liberation Sans,Arial,Helvetica,sans-serif" font-weight="700" font-size="10" letter-spacing=".3" fill="#6fd08a">MagBIO</text></g></svg>'''
st.markdown(
    '<div class="hero">' + HERO_ICON + "<div><h1>MagBIO LCA Hub</h1>"
    "<p><b>Life cycle sustainability of magnetobot biomanufacturing</b><br>"
    "Work Package 4 · Horizon Europe MSCA, grant 101299576 · hosted by Europe for Business (EFB)</p></div></div>",
    unsafe_allow_html=True,
)
if not signed_in:
    st.caption(":material/login: Project partners: open the side menu (») at the top left to sign in.")

public_tabs = [
    ":material/dashboard: Overview",
    ":material/view_in_ar: Functional unit and boundary",
    ":material/verified_user: Method and trust",
    ":material/draw: Draw the boundary",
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

with tabs[public_tabs[3]]:
    st.caption(
        "Practice: build the proposed MagBIO system boundary yourself. Drag each piece to its place, or tap the piece "
        "and then its place. Red arrows are emissions, the effects the LCA is there to measure. This is a proposal "
        "for discussion with the partners, not a project decision. Under \"Build your own\" you can make your own cards; "
        "cards and progress stay in this browser only and are not sent anywhere. Do not type confidential project data "
        "into cards or saved pictures."
    )
    import streamlit.components.v1 as components

    components.html(
        (ROOT / "app" / "static" / "boundary_magbio.html").read_text(encoding="utf-8"), height=900, scrolling=True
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

# ---------- EU funding statement (GA Art. 17.2-17.3, pp. 29-30) ----------
st.markdown("---")
st.markdown(
    '<div style="display:flex;gap:12px;align-items:flex-start;font-size:12px;line-height:1.45;color:#0B2E59">'
    + EU_EMBLEM
    + "<div><b>Funded by the European Union</b> · Horizon Europe, Marie Skłodowska-Curie Actions, grant agreement "
    "No 101299576 (MagBIO). Views and opinions expressed are however those of the author(s) only and do not "
    "necessarily reflect those of the European Union or the European Research Executive Agency (REA). Neither the "
    "European Union nor the granting authority can be held responsible for them.<br>"
    "Created by Eng. Maghraby Elseify.</div></div>",
    unsafe_allow_html=True,
)
