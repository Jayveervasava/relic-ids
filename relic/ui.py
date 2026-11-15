"""Shared UI: design system, theme and reusable components for the Streamlit pages."""
from __future__ import annotations

import os

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLES = os.path.join(ROOT, "samples")
MODELS = os.path.join(ROOT, "models")
ASSETS = os.path.join(ROOT, "assets")
RESULTS = os.path.join(ROOT, "experiments", "results")

# ---------------------------------------------------------------- colours
TEAL, AMBER, INDIGO, CORAL, SKY, MUTED = "#2ee6b6", "#f5b942", "#8b93ff", "#ff6b5b", "#4fb3ff", "#7d8ba0"
LAYER_COLOR = {"L1": AMBER, "L2": TEAL, "L3": INDIGO}
SEV_COLOR = {"Critical": "#ff4d6d", "High": CORAL, "Medium": AMBER, "Low": SKY, "None": MUTED}
TYPE_ORDER = ["DoS", "Reconnaissance", "Brute force", "Exploits", "Fuzzers", "Generic", "Backdoor",
              "Shellcode", "Worms", "Analysis", "Anomaly", "Unknown"]
PALETTE = [TEAL, AMBER, INDIGO, CORAL, SKY, "#d77bd8", "#9bd65c", "#ff9f6b"]
TYPE_COLOR = {"DoS": CORAL, "Reconnaissance": AMBER, "Brute force": "#d77bd8", "Exploits": INDIGO,
              "Fuzzers": "#9bd65c", "Generic": SKY, "Backdoor": "#ff4d6d", "Shellcode": "#3fd0e0",
              "Worms": "#c2e05a", "Analysis": "#c49a74", "Anomaly": TEAL, "Unknown": MUTED}

pio.templates["relic"] = go.layout.Template(layout=dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#c9d3df", family="Inter, system-ui, sans-serif", size=12.5),
    title=dict(font=dict(family="Sora, Inter, sans-serif", size=15, color="#e8eef5")),
    colorway=PALETTE,
    xaxis=dict(gridcolor="#1c2533", zerolinecolor="#2a3546", linecolor="#2a3546"),
    yaxis=dict(gridcolor="#1c2533", zerolinecolor="#2a3546", linecolor="#2a3546"),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11.5)),
    hoverlabel=dict(bgcolor="#111823", bordercolor="#2a3546", font=dict(family="IBM Plex Mono, monospace")),
    margin=dict(l=10, r=10, t=44, b=10)))
pio.templates.default = "plotly_dark+relic"


def type_color(t: str) -> str:
    return TYPE_COLOR.get(t, MUTED)


# ---------------------------------------------------------------- icons (inline SVG, stroke style)
_IC = {
    "shield": '<path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 12l6-6"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "alert": '<path d="M12 3l9 16H3z"/><path d="M12 10v4M12 17h.01"/>',
    "flow": '<path d="M3 7h13l-3-3M21 17H8l3 3"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "rule": '<path d="M4 6h16M4 12h10M4 18h7"/><circle cx="18" cy="16" r="3"/>',
    "tree": '<circle cx="12" cy="5" r="2"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/><path d="M12 7v4M12 11l-6 5M12 11l6 5"/>',
    "brain": '<path d="M9 4a3 3 0 00-3 3 3 3 0 00-2 5 3 3 0 002 5 3 3 0 006 0V4z"/><path d="M15 4a3 3 0 013 3 3 3 0 012 5 3 3 0 01-2 5 3 3 0 01-6 0"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 002 3h10a2 2 0 002-3l-5-9V3"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
    "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 018 0v4"/>',
    "file": '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4M9 13h6M9 17h6"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "github": '<path d="M9 19c-4 1.5-4-2-6-2m12 4v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 00-1.3-3.2 4.2 4.2 0 00-.1-3.2s-1-.3-3.4 1.3a11.6 11.6 0 00-6 0C6.8 2.8 5.8 3.1 5.8 3.1a4.2 4.2 0 00-.1 3.2A4.6 4.6 0 004.4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
}


def icon(name: str, size: int = 18, color: str = "currentColor") -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{_IC.get(name, "")}</svg>')


# ---------------------------------------------------------------- global stylesheet
_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
:root{--ink:#090d13;--panel:#0f1620;--panel2:#131c28;--line:#1e2938;--line2:#2a3648;--txt:#e8eef5;--txt1:#b4c0cf;--txt2:#7d8ba0;
--teal:#2ee6b6;--amber:#f5b942;--indigo:#8b93ff;--coral:#ff6b5b;--sky:#4fb3ff;--r:16px}
html,body,[class*="css"],.stMarkdown,p,li,label{font-family:'Inter',system-ui,sans-serif}
h1,h2,h3,h4,.stTabs [data-baseweb="tab"]{font-family:'Sora','Inter',sans-serif !important;letter-spacing:-.01em}
.stApp{background:
  radial-gradient(900px 420px at 88% -8%, rgba(46,230,182,.10), transparent 60%),
  radial-gradient(700px 380px at 8% 2%, rgba(245,185,66,.07), transparent 60%),
  radial-gradient(rgba(140,160,190,.10) 1px, transparent 1px) 0 0/22px 22px,
  var(--ink)}
.block-container{padding-top:2.2rem;max-width:1340px}
header[data-testid="stHeader"]{background:transparent}
/* sidebar */
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#0c121a,#0a0f16);border-right:1px solid var(--line)}
[data-testid="stSidebarNavSeparator"]{border-color:var(--line)}
[data-testid="stNavSectionHeader"],[data-testid="stSidebarNav"] header{font-family:'IBM Plex Mono',monospace !important;font-size:.68rem !important;
  letter-spacing:.18em;text-transform:uppercase;color:var(--txt2) !important}
[data-testid="stSidebarNavLink"]{border-radius:10px;margin:2px 0;transition:background .2s}
[data-testid="stSidebarNavLink"]:hover{background:rgba(46,230,182,.06)}
[data-testid="stSidebarNavLink"][aria-current="page"]{background:linear-gradient(90deg,rgba(46,230,182,.16),rgba(46,230,182,.02));
  box-shadow:inset 3px 0 0 var(--teal)}
[data-testid="stLogo"]{height:3rem !important;max-width:15rem}
/* native widgets */
[data-testid="stMetric"]{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:14px;padding:14px 16px}
[data-testid="stMetricValue"]{font-family:'Sora',sans-serif;font-size:1.75rem;font-weight:700}
[data-testid="stMetricLabel"] p{font-family:'IBM Plex Mono',monospace;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--txt2)}
.stTabs [data-baseweb="tab-list"]{gap:4px;border-bottom:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{border-radius:10px 10px 0 0;padding:8px 14px}
.stTabs [aria-selected="true"]{background:rgba(46,230,182,.08)}
[data-testid="stExpander"]{border:1px solid var(--line);border-radius:14px;background:var(--panel)}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"]{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:var(--r);padding:8px}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:600;border:1px solid var(--line2)}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,var(--teal),#7ef0cf);color:#06110d;border:0;box-shadow:0 8px 22px rgba(46,230,182,.18)}
[data-testid="stPageLink"] a{border:1px solid var(--line2);border-radius:12px;padding:.55rem .9rem;background:var(--panel)}
[data-testid="stPageLink"] a:hover{border-color:var(--teal);background:rgba(46,230,182,.06)}
hr{border-color:var(--line) !important}
/* components */
.rl-hero{position:relative;overflow:hidden;border-radius:22px;padding:38px 40px;border:1px solid var(--line);
  background:radial-gradient(600px 300px at 100% 0%,rgba(46,230,182,.14),transparent 60%),
             radial-gradient(500px 260px at 0% 100%,rgba(245,185,66,.10),transparent 60%),linear-gradient(180deg,#111a25,#0d141d)}
.rl-hero:after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 46px,rgba(255,255,255,.018) 46px 47px);pointer-events:none}
.rl-hero-grid{display:grid;grid-template-columns:1.5fr .5fr;gap:32px;align-items:center;position:relative;z-index:1}
.rl-eyebrow{display:inline-flex;align-items:center;gap:8px;font:500 .7rem 'IBM Plex Mono',monospace;letter-spacing:.2em;text-transform:uppercase;
  color:var(--teal);border:1px solid rgba(46,230,182,.3);background:rgba(46,230,182,.06);padding:5px 12px;border-radius:999px}
.rl-dot{width:7px;height:7px;border-radius:50%;background:var(--teal);box-shadow:0 0 10px var(--teal);animation:rlp 1.8s ease-in-out infinite}
@keyframes rlp{50%{opacity:.35}}
.rl-hero h1{font:800 clamp(1.9rem,3.2vw,2.9rem)/1.12 'Sora',sans-serif;margin:16px 0 0;color:var(--txt)}
.rl-g1{background:linear-gradient(90deg,var(--teal),#9af5dc);-webkit-background-clip:text;background-clip:text;color:transparent}
.rl-g2{background:linear-gradient(90deg,var(--amber),#ffd98a);-webkit-background-clip:text;background-clip:text;color:transparent}
.rl-hero p.sub{color:var(--txt1);font-size:1.02rem;max-width:640px;margin-top:14px;line-height:1.6}
.rl-hstats{display:flex;gap:22px 34px;margin-top:24px;flex-wrap:wrap}
.rl-hstats b{display:block;font:700 1.3rem 'Sora',sans-serif;color:var(--txt)}
.rl-hstats small{font:500 .68rem 'IBM Plex Mono',monospace;letter-spacing:.12em;color:var(--txt2);text-transform:uppercase}
.rl-ring{display:flex;flex-direction:column;align-items:center;gap:8px}
.rl-ring .c{position:relative;width:190px;height:190px}
.rl-ring .c b{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;font:800 2.3rem 'Sora',sans-serif;color:var(--txt)}
.rl-ring .c b small{font:500 .64rem 'IBM Plex Mono',monospace;letter-spacing:.14em;color:var(--txt2);margin-top:2px}
.rl-ring .cap{font-size:.85rem;color:var(--txt1);text-align:center;max-width:220px}
.rl-pipe{display:flex;align-items:stretch;gap:0;margin:22px 0 4px}
.rl-step{flex:1;border:1px solid var(--line2);border-radius:14px;padding:12px 14px;background:var(--panel)}
.rl-step b{display:block;font:600 .74rem 'IBM Plex Mono',monospace;letter-spacing:.14em;text-transform:uppercase}
.rl-step span{font-size:.82rem;color:var(--txt1)}
.rl-arrow{width:34px;display:flex;align-items:center;justify-content:center;color:var(--txt2);font:600 1rem 'IBM Plex Mono',monospace}
.rl-layers{flex:1.5;display:flex;flex-direction:column;gap:6px}
.rl-layers .rl-step{padding:8px 12px}
.rl-sec{display:flex;align-items:center;gap:10px;margin:30px 0 14px;font:600 .74rem 'IBM Plex Mono',monospace;letter-spacing:.18em;text-transform:uppercase;color:var(--txt2)}
.rl-sec:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,var(--line2),transparent)}
.rl-sec svg{color:var(--teal)}
.rl-sec .tag{border:1px solid var(--line2);border-radius:999px;padding:2px 9px;font-size:.62rem;letter-spacing:.1em;color:var(--txt2)}
.rl-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
.rl-kpi{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:var(--r);padding:18px 18px 16px;
  background:linear-gradient(180deg,var(--panel2),var(--panel));transition:transform .25s,border-color .25s}
.rl-kpi:hover{transform:translateY(-3px);border-color:var(--line2)}
.rl-kpi:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--c)}
.rl-kpi .top{display:flex;justify-content:space-between;align-items:center}
.rl-kpi .ic{width:34px;height:34px;border-radius:10px;display:flex;align-items:center;justify-content:center;color:var(--c);background:color-mix(in srgb,var(--c) 14%,transparent)}
.rl-kpi .num{font:700 1.95rem/1.05 'Sora',sans-serif;color:var(--txt);margin-top:12px}
.rl-kpi .lbl{font-size:.86rem;color:var(--txt1);margin-top:5px}
.rl-kpi .sub{font:400 .72rem 'IBM Plex Mono',monospace;color:var(--txt2);margin-top:8px}
.rl-kpi .bar{height:4px;border-radius:4px;background:rgba(255,255,255,.06);margin-top:12px;overflow:hidden}
.rl-kpi .bar i{display:block;height:100%;border-radius:4px;background:var(--c)}
.rl-panel{border:1px solid var(--line);border-radius:var(--r);background:linear-gradient(180deg,var(--panel2),var(--panel));overflow:hidden}
.rl-panel .hd{display:flex;align-items:center;justify-content:space-between;padding:14px 18px;border-bottom:1px solid var(--line)}
.rl-panel .hd h4{margin:0;font:600 .95rem 'Sora',sans-serif;display:flex;gap:9px;align-items:center}
.rl-panel .hd h4 svg{color:var(--teal)}
.rl-panel .hd .tag{font:500 .66rem 'IBM Plex Mono',monospace;color:var(--txt2);border:1px solid var(--line2);border-radius:999px;padding:2px 9px}
.rl-feed .it{display:flex;gap:12px;padding:13px 18px;border-bottom:1px solid rgba(255,255,255,.035)}
.rl-feed .it:last-child{border-bottom:0}
.rl-feed .dt{width:9px;height:9px;border-radius:50%;margin-top:6px;flex-shrink:0;background:var(--c);box-shadow:0 0 9px var(--c)}
.rl-feed b{font-size:.9rem;font-weight:600;color:var(--txt)}
.rl-feed .ev{font-size:.82rem;color:var(--txt1);margin-top:2px}
.rl-feed .mt{font:400 .7rem 'IBM Plex Mono',monospace;color:var(--txt2);margin-top:5px;display:flex;gap:10px;flex-wrap:wrap}
.sev{display:inline-block;padding:1px 9px;border-radius:999px;font:600 .68rem 'IBM Plex Mono',monospace;letter-spacing:.04em;text-transform:uppercase}
.rl-layer{border:1px solid var(--line);border-top:3px solid var(--c);border-radius:var(--r);padding:18px;min-height:292px;
  background:linear-gradient(180deg,color-mix(in srgb,var(--c) 7%,var(--panel2)),var(--panel))}
.rl-layer .k{font:600 .68rem 'IBM Plex Mono',monospace;letter-spacing:.16em;color:var(--c)}
.rl-layer h4{margin:6px 0 8px;font:700 1.08rem 'Sora',sans-serif}
.rl-layer p{color:var(--txt1);font-size:.88rem;line-height:1.55;margin:0}
.rl-layer .facts{margin-top:14px;display:flex;flex-direction:column;gap:6px}
.rl-layer .facts div{display:flex;justify-content:space-between;font:400 .74rem 'IBM Plex Mono',monospace;color:var(--txt2);border-top:1px dashed var(--line2);padding-top:6px}
.rl-layer .facts b{color:var(--txt);font-weight:600}
.rl-call{border:1px solid rgba(245,185,66,.35);background:linear-gradient(90deg,rgba(245,185,66,.09),rgba(245,185,66,.02));border-radius:var(--r);padding:18px 20px}
.rl-call h4{margin:0 0 6px;font:700 1rem 'Sora',sans-serif;color:var(--amber)}
.rl-call p{margin:0;color:var(--txt1);font-size:.9rem;line-height:1.6}
.rl-ph{margin-bottom:6px}
.rl-ph .eb{font:600 .7rem 'IBM Plex Mono',monospace;letter-spacing:.2em;text-transform:uppercase;color:var(--teal)}
.rl-ph h1{font:800 2.05rem/1.15 'Sora',sans-serif;margin:6px 0 6px}
.rl-ph p{color:var(--txt1);max-width:860px;margin:0}
.rl-foot{margin-top:38px;padding:18px 0 6px;border-top:1px solid var(--line);display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;
  font:400 .74rem 'IBM Plex Mono',monospace;color:var(--txt2)}
.rl-foot a{color:var(--txt1);text-decoration:none}
.muted{color:var(--txt2)}
.layer{border:1px solid var(--line);border-radius:14px;padding:1rem 1.1rem;height:100%;background:var(--panel)}
@media (max-width:1000px){.rl-hero-grid{grid-template-columns:1fr}.rl-pipe{flex-direction:column}.rl-arrow{width:auto;height:22px;transform:rotate(90deg)}}
</style>"""


def style():
    st.markdown(_CSS, unsafe_allow_html=True)


def html(s: str):
    st.markdown(s, unsafe_allow_html=True)


def page_header(eyebrow: str, title: str, sub: str = ""):
    html(f'<div class="rl-ph"><div class="eb">{eyebrow}</div><h1>{title}</h1>'
         + (f"<p>{sub}</p>" if sub else "") + "</div>")


def section(title: str, ic: str = "layers", tag: str = ""):
    html(f'<div class="rl-sec">{icon(ic, 15)}<span>{title}</span>'
         + (f'<span class="tag">{tag}</span>' if tag else "") + "</div>")


def kpis(cards: list[dict]):
    out = []
    for c in cards:
        bar = f'<div class="bar"><i style="width:{max(0, min(100, c["bar"]))}%"></i></div>' if "bar" in c else ""
        out.append(f'<div class="rl-kpi" style="--c:{c["color"]}"><div class="top"><div class="ic">{icon(c["icon"], 17)}</div></div>'
                   f'<div class="num">{c["value"]}</div><div class="lbl">{c["label"]}</div>'
                   f'<div class="sub">{c.get("sub", "")}</div>{bar}</div>')
    html('<div class="rl-kpis">' + "".join(out) + "</div>")


def ring(value: float, label: str, caption: str, color_a: str = TEAL, color_b: str = AMBER) -> str:
    """Circular progress ring (value in 0..1)."""
    r, c = 80, 2 * 3.14159 * 80
    off = c * (1 - max(0.0, min(1.0, value)))
    return (f'<div class="rl-ring"><div class="c"><svg width="190" height="190" viewBox="0 0 190 190">'
            f'<defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{color_a}"/>'
            f'<stop offset="1" stop-color="{color_b}"/></linearGradient></defs>'
            f'<circle cx="95" cy="95" r="{r}" fill="none" stroke="rgba(255,255,255,.06)" stroke-width="13"/>'
            f'<circle cx="95" cy="95" r="{r}" fill="none" stroke="url(#rg)" stroke-width="13" stroke-linecap="round" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" transform="rotate(-90 95 95)"/></svg>'
            f'<b>{label}</b></div><div class="cap">{caption}</div></div>')


def panel(title: str, body_html: str, ic: str = "layers", tag: str = ""):
    html(f'<div class="rl-panel"><div class="hd"><h4>{icon(ic, 16)}{title}</h4>'
         + (f'<span class="tag">{tag}</span>' if tag else "") + f"</div>{body_html}</div>")


def sev_badge(sev: str) -> str:
    c = SEV_COLOR.get(sev, MUTED)
    return f'<span class="sev" style="background:{c}22;color:{c};border:1px solid {c}66">{sev}</span>'


def footer():
    html('<div class="rl-foot"><span>RELIC-IDS · Jayveer Vasava · M.Tech Cyber Security, Parul University</span>'
         '<span><a href="https://github.com/jayveervasava/relic-ids" target="_blank">github.com/jayveervasava/relic-ids</a>'
         ' · every number on this site is read from the released result files</span></div>')


def ensure_state():
    for k, v in {"result": None, "result_meta": None, "flows": None}.items():
        st.session_state.setdefault(k, v)
