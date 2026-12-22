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
