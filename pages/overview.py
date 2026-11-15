import json
import os

import plotly.graph_objects as go
import streamlit as st

from relic.ui import (style, html, section, kpis, ring, panel, sev_badge, footer, icon, MODELS, RESULTS,
                      TEAL, AMBER, INDIGO, CORAL, SKY, SEV_COLOR, LAYER_COLOR)

style()
card = json.load(open(os.path.join(MODELS, "model_card.json")))
demo = json.load(open(os.path.join(RESULTS, "demo_eval.json")))
relic = json.load(open(os.path.join(RESULTS, "relic.json")))

full, live = card["full"], card["live"]
sc = demo["per_scenario"]
attack_flows = sum(v["flows"] for k, v in sc.items() if k != "Normal")
attack_caught = sum(round(v["combined"] * v["flows"]) for k, v in sc.items() if k != "Normal")
normal = sc["Normal"]
xgb_cost = next(c for c in relic["cost"] if c["model"] == "XGBoost")
evade = next(a for a in relic["adversarial"] if a["dataset"] == "UNSW-NB15" and a["k"] == 1 and a["alpha"] == 1.0)

# ------------------------------------------------------------------ hero
hero_left = (
    '<span class="rl-eyebrow"><span class="rl-dot"></span>Network intrusion detection · PCAP · flow CSV · live capture</span>'
    '<h1>Three-layer <span class="rl-g1">hybrid</span> intrusion detection that <span class="rl-g2">explains</span> every alert</h1>'
    '<p class="sub">RELIC-IDS turns packets into flows and scores each flow with behaviour rules, a baseline of your own '
    'network and a supervised model. Every alert carries the evidence behind it, and every number on this site comes '
    'from the released experiments.</p>'
    '<div class="rl-hstats">'
    f'<div><b>{demo["flows"]:,}</b><small>flows in demo run</small></div>'
    f'<div><b>{attack_caught:,}/{attack_flows:,}</b><small>attack flows caught</small></div>'
    f'<div><b>{full["f1"]:.3f}</b><small>F1 · UNSW-NB15 test set</small></div>'
    f'<div><b>{xgb_cost["latency_ms"]:.2f} ms</b><small>per-flow model latency</small></div>'
    '</div>')
hero_right = ring(attack_caught / attack_flows, f'{attack_caught / attack_flows:.0%}<small>DETECTED</small>',
                  f'Scripted demo capture: port scan, SYN and UDP floods, brute force. '
                  f'{normal["combined"]:.1%} of normal flows flagged.')
html(f'<div class="rl-hero"><div class="rl-hero-grid"><div>{hero_left}</div>{hero_right}</div></div>')

c1, c2, c3, c4 = st.columns(4)
c1.page_link("pages/detect.py", label="Analyse traffic", icon=":material/radar:")
c2.page_link("pages/investigate.py", label="Investigate alerts", icon=":material/manage_search:")
c3.page_link("pages/attack_lab.py", label="Try to evade the IDS", icon=":material/science:")
c4.page_link("pages/research.py", label="Research results", icon=":material/insights:")

# ------------------------------------------------------------------ pipeline
section("Detection pipeline", "flow", "how a packet becomes a verdict")
html(
    '<div class="rl-pipe">'
    f'<div class="rl-step" style="border-color:{SKY}66"><b style="color:{SKY}">1 · Capture</b><span>PCAP / PCAPNG upload, flow CSV or live interface</span></div>'
    '<div class="rl-arrow">→</div>'
    f'<div class="rl-step" style="border-color:{SKY}66"><b style="color:{SKY}">2 · Flow builder</b><span>bidirectional flows · 42 UNSW-NB15-style features</span></div>'
    '<div class="rl-arrow">→</div>'
    '<div class="rl-layers">'
    f'<div class="rl-step" style="border-color:{AMBER}88"><b style="color:{AMBER}">L1 · Behaviour rules</b><span>scan · sweep · SYN/UDP/ICMP flood · brute force</span></div>'
    f'<div class="rl-step" style="border-color:{TEAL}88"><b style="color:{TEAL}">L2 · Site baseline</b><span>Isolation Forest fitted on your normal traffic</span></div>'
    f'<div class="rl-step" style="border-color:{INDIGO}88"><b style="color:{INDIGO}">L3 · ML model</b><span>XGBoost · shown as advice with SHAP reasons</span></div>'
    '</div>'
    '<div class="rl-arrow">→</div>'
    f'<div class="rl-step" style="border-color:{CORAL}66"><b style="color:{CORAL}">3 · Verdict</b><span>alert if L1 or L2 fires · type, severity, evidence, PDF report</span></div>'
    '</div>')

# ------------------------------------------------------------------ KPIs
section("Measured results", "chart", "from the result files")
kpis([
    dict(icon="target", color=TEAL, value=f"{attack_caught / attack_flows:.0%}", label="Scripted attack flows detected",
         sub=f"{attack_caught:,} of {attack_flows:,} · combined verdict", bar=100 * attack_caught / attack_flows),
    dict(icon="eye", color=AMBER, value=f"{normal['combined']:.1%}", label="Normal flows flagged",
         sub=f"vs {normal['L3_ml_only']:.1%} by the ML model alone", bar=100 * normal["combined"]),
    dict(icon="shield", color=INDIGO, value=f"{full['f1']:.3f}", label="F1 on official UNSW-NB15 test set",
         sub=f"recall {full['recall']:.3f} · ROC-AUC {full['auc']:.3f}", bar=100 * full["f1"]),
    dict(icon="flow", color=SKY, value=f"{demo['flows']:,}", label="Flows built from the demo capture",
         sub=f"{demo['packets']:,} packets · {demo['extract_seconds']:.1f} s", bar=100),
    dict(icon="bolt", color=CORAL, value=f"{xgb_cost['throughput_fps'] / 1000:,.0f}k/s", label="Model throughput (1 CPU thread)",
         sub=f"{xgb_cost['latency_ms']:.2f} ms per flow · {xgb_cost['size_kb']:.0f} KB model", bar=80),
])

# ------------------------------------------------------------------ chart + incidents
section("Demo capture, layer by layer", "radar", "samples/demo_traffic.pcap")
left, right = st.columns([1.15, 1])
with left:
    names = list(sc.keys())
    fig = go.Figure()
    for key, lab, col in (("L3_ml_only", "L3 ML model alone", INDIGO), ("L1_rules", "L1 rules", AMBER),
                          ("L2_baseline", "L2 site baseline", TEAL), ("combined", "Combined verdict", CORAL)):
        fig.add_bar(x=[f"{n}<br><sub>{sc[n]['flows']:,} flows</sub>" for n in names], y=[sc[n][key] for n in names],
                    name=lab, marker_color=col, marker_line_width=0,
                    text=[f"{sc[n][key]:.0%}" for n in names], textposition="outside", textfont=dict(size=10))
    fig.update_layout(title="Share of flows flagged by each layer", barmode="group", bargap=0.22, height=380,
                      yaxis=dict(tickformat=".0%", range=[0, 1.15]),
                      legend=dict(orientation="h", y=-0.2, x=0))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
with right:
    rows = []
    for inc in demo["incidents"]:
        c = SEV_COLOR.get(inc["severity"], SKY)
        tg = ", ".join(inc["targets"])
        rows.append(f'<div class="it" style="--c:{c}"><span class="dt"></span><div><b>{inc["detector"]} · {inc["attack_type"]}</b>'
                    f'<div class="ev">{inc["evidence"]}</div><div class="mt">{sev_badge(inc["severity"])}'
                    f'<span>{inc["flows"]:,} flows</span><span>{inc["sources"]:,} source(s)</span><span>→ {tg}</span></div></div></div>')
    panel("Incidents found in the demo capture", '<div class="rl-feed">' + "".join(rows) + "</div>", "alert",
          f'{demo["alerts"]:,} alerting flows')

# ------------------------------------------------------------------ layers
section("Three independent layers", "layers")
l1, l2, l3 = st.columns(3)
with l1:
    html(f'<div class="rl-layer" style="--c:{AMBER}"><div class="k">LAYER 1</div><h4>Behaviour rules</h4>'
         '<p>Port scans, host sweeps, SYN, UDP and ICMP floods and brute-force logins, found from how a host behaves '
         'across many flows. Transparent thresholds that hold on any network.</p><div class="facts">'
         f'<div>detection rules<b>6</b></div><div>demo attack flows caught<b>{sum(round(v["L1_rules"] * v["flows"]) for k, v in sc.items() if k != "Normal"):,}</b></div>'
         f'<div>normal flows flagged<b>{normal["L1_rules"]:.0%}</b></div></div></div>')
with l2:
    html(f'<div class="rl-layer" style="--c:{TEAL}"><div class="k">LAYER 2</div><h4>Site baseline</h4>'
         '<p>An Isolation Forest learns what normal traffic looks like on your own network and flags flows that do '
         'not fit, covering behaviour no rule describes. Refit it whenever the network changes.</p><div class="facts">'
         '<div>model<b>Isolation Forest · 200 trees</b></div><div>false-alarm target<b>1% of baseline traffic</b></div>'
         f'<div>demo threshold<b>{demo["baseline_threshold"]:.3f}</b></div></div></div>')
with l3:
    html(f'<div class="rl-layer" style="--c:{INDIGO}"><div class="k">LAYER 3</div><h4>Supervised ML model</h4>'
         '<p>XGBoost trained on UNSW-NB15. It is the detector for UNSW-format records and an advisory signal with '
         'SHAP explanations on your own traffic, where lab-trained models transfer poorly.</p><div class="facts">'
         f'<div>full model · {full["n_features"]} features<b>F1 {full["f1"]:.3f}</b></div>'
         f'<div>hardened live model · {live["n_features"]} features<b>F1 {live["f1"]:.3f}</b></div>'
         f'<div>alone on demo normal traffic<b>{normal["L3_ml_only"]:.0%} flagged</b></div></div></div>')

section("Why the ML model does not decide alone", "lock")
html(f'<div class="rl-call"><h4>One header field was enough to evade the standard model</h4><p>Setting only the IP time-to-live '
     f'(sttl) of detected UNSW-NB15 attacks to its benign median left <b>{evade["detection_rate"]:.2%}</b> of '
     f'{evade["n_attacks"]:,} attacks detected. The live model therefore drops TTL and six other testbed artefacts '
     f'(F1 {live["f1"]:.3f} vs {full["f1"]:.3f}), and the verdict on real traffic comes from rules and the site baseline. '
     'Try it yourself in the Attack lab.</p></div>')

with st.expander("What runs where"):
    st.markdown(
        "- **PCAP and CSV upload** work anywhere, including this hosted demo.\n"
        "- **Live capture** works only when you run the app on your own machine with capture rights: "
        "run as Administrator with [Npcap](https://npcap.com) installed on Windows, or with `sudo` on Linux.\n"
        "- Analysis history is stored in a local SQLite file (`relic_history.db`).\n"
        "- The demo numbers above are reproduced by `python experiments/code/eval_demo.py`.")
footer()
