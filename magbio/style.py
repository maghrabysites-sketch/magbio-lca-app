"""Look: light green acrylic background, dark blue acrylic icons."""

CSS = """
<style>
.stApp {
  background:
    radial-gradient(1200px 600px at 10% -10%, rgba(255,255,255,.85), transparent 60%),
    radial-gradient(900px 500px at 110% 10%, rgba(180,230,195,.9), transparent 60%),
    linear-gradient(160deg, #EAF8EE 0%, #D5F0DD 55%, #C7EAD2 100%);
}
/* acrylic panels */
[data-testid="stMetric"], [data-testid="stDataFrame"], [data-testid="stAlert"], div.acrylic {
  background: rgba(255,255,255,.45);
  backdrop-filter: blur(14px) saturate(140%);
  -webkit-backdrop-filter: blur(14px) saturate(140%);
  border: 1px solid rgba(255,255,255,.75);
  border-radius: 16px;
  box-shadow: 0 6px 24px rgba(11,46,89,.10);
  padding: 10px 14px;
}
/* dark blue acrylic icons */
[data-testid="stIconMaterial"], span.material-symbols-rounded {
  color: #F2F7FF !important;
  background: linear-gradient(145deg, rgba(20,64,120,.95), rgba(11,46,89,.85));
  border-radius: 9px;
  padding: 3px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.35), 0 3px 8px rgba(11,46,89,.35);
}
h1, h2, h3 { color: #0B2E59; }
button[data-baseweb="tab"] p { font-weight: 600; color: #0B2E59; }
.trust-table td, .trust-table th { padding: 6px 10px; border-bottom: 1px solid rgba(11,46,89,.12); vertical-align: top; }
.trust-table { border-collapse: collapse; width: 100%; font-size: 0.9rem; }
/* hero banner */
.hero{display:flex;gap:18px;align-items:center;padding:22px 24px;margin:4px 0 14px;border-radius:24px;color:#fff;
  background:radial-gradient(600px 240px at 0% 0%,rgba(111,208,138,.35),transparent 60%),linear-gradient(135deg,#142a63 0%,#0B2E59 60%,#123a73 100%);
  box-shadow:0 14px 36px rgba(11,46,89,.28);animation:rise .7s cubic-bezier(.2,.8,.2,1) both}
.hero svg{width:76px;height:76px;flex:none;border-radius:20px;box-shadow:0 8px 20px rgba(0,0,0,.3)}
.hero svg .ring{transform-origin:50px 50px;animation:spin 1.6s cubic-bezier(.2,.8,.2,1) both}
.hero h1{color:#fff !important;margin:0 !important;padding:0 !important;font-size:2.1rem;line-height:1.1}
.hero p{margin:6px 0 0;color:#c9d5f3;font-size:.95rem;line-height:1.4}
.hero b{color:#fff}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes spin{from{transform:rotate(-120deg) scale(.6);opacity:0}to{transform:none;opacity:1}}
[data-testid="stTabs"]{animation:rise .7s .15s cubic-bezier(.2,.8,.2,1) both}
/* tabs as pills */
[data-baseweb="tab-list"]{gap:6px}
button[data-baseweb="tab"]{border-radius:999px !important;padding:6px 14px !important;background:rgba(255,255,255,.5)}
button[data-baseweb="tab"][aria-selected="true"]{background:#0B2E59}
button[data-baseweb="tab"][aria-selected="true"] p{color:#fff}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none}
/* phones */
@media (max-width: 640px){
  .block-container{padding:1rem .8rem 3rem !important}
  .hero{padding:16px;gap:14px;border-radius:20px}
  .hero svg{width:58px;height:58px;border-radius:16px}
  .hero h1{font-size:1.55rem}
  .hero p{font-size:.84rem}
  [data-baseweb="tab-list"]{overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}
  button[data-baseweb="tab"] p{font-size:.88rem}
  [data-testid="stMetric"],div.acrylic{border-radius:14px;padding:10px 12px}
  [data-testid="stMetricValue"]{font-size:1.25rem}
  h2{font-size:1.35rem} h3{font-size:1.15rem}
}
@media (prefers-reduced-motion: reduce){.hero,.hero svg .ring,[data-testid="stTabs"]{animation:none}}
</style>
"""

LOGIN_CSS = """
<style>
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none; }
.block-container { padding-top: 7vh; }
.login-head { text-align: center; margin-bottom: 8px; }
.login-head h1 { margin: 10px 0 2px 0; font-size: 2rem; color: #0B2E59; }
.login-head p { color: #2C4A6B; font-size: 0.95rem; margin: 0 0 14px 0; }
.login-badge { display: inline-flex; width: 64px; height: 64px; border-radius: 18px; align-items: center;
  justify-content: center; background: linear-gradient(145deg, rgba(20,64,120,.95), rgba(11,46,89,.85));
  box-shadow: inset 0 1px 0 rgba(255,255,255,.35), 0 8px 20px rgba(11,46,89,.35); }
.login-badge span { color: #F2F7FF; font-size: 36px; }
[data-testid="stForm"] { background: rgba(255,255,255,.5); backdrop-filter: blur(16px) saturate(150%);
  -webkit-backdrop-filter: blur(16px) saturate(150%); border: 1px solid rgba(255,255,255,.8) !important;
  border-radius: 20px; box-shadow: 0 12px 36px rgba(11,46,89,.14); padding: 22px 24px 18px 24px; }
.login-foot { text-align: center; color: #2C4A6B; font-size: 0.82rem; margin-top: 14px; line-height: 1.5; }
.login-foot span { font-size: 16px; vertical-align: -3px; color: #0B2E59; }
</style>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,500,1,0" />
"""
