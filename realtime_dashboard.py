import streamlit as st
import pandas as pd
import json
from datetime import datetime
from collections import deque
from risk_scoring import get_risk_scores
import plotly.graph_objects as go

st.set_page_config(
    layout="wide",
    page_title="APT // LIVE RISK MONITOR",
    page_icon="⚠",
    initial_sidebar_state="collapsed"
)

# ── THEME ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500&family=Exo+2:wght@300;400;500;600;700&family=Syne:wght@600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Exo 2', sans-serif;
    background-color: #060810;
    color: #c8d8e8;
}
.stApp {
    background: #060810;
    background-image:
        radial-gradient(ellipse 80% 40% at 50% -10%, rgba(0,255,170,0.06) 0%, transparent 60%),
        repeating-linear-gradient(0deg, transparent, transparent 39px, rgba(0,255,170,0.03) 40px),
        repeating-linear-gradient(90deg, transparent, transparent 39px, rgba(0,255,170,0.03) 40px);
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem 3rem; max-width: 1600px; }

/* === HEADER === */
.apt-header {
    display: flex;
    align-items: center;
    gap: 1.5rem;
    border-bottom: 1px solid rgba(0,255,170,0.2);
    padding-bottom: 1.5rem;
    margin-bottom: 2.5rem;
    position: relative;
}
.apt-header::after {
    content: '';
    position: absolute;
    bottom: -1px; left: 0;
    width: 200px; height: 1px;
    background: linear-gradient(90deg, #00ffaa, transparent);
    box-shadow: 0 0 12px #00ffaa;
}
.apt-title {
    font-family: 'Syne', sans-serif;
    font-weight: 900;
    font-size: 1.8rem;
    letter-spacing: 0.15em;
    color: #fff;
    text-transform: uppercase;
    line-height: 1;
}
.apt-title span { color: #00ffaa; }
.apt-subtitle {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: #00ffaa;
    letter-spacing: 0.3em;
    opacity: 0.7;
    margin-top: 4px;
}
.status-pill {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    color: #00ffaa;
    border: 1px solid rgba(0,255,170,0.3);
    padding: 6px 14px;
    border-radius: 2px;
    background: rgba(0,255,170,0.04);
}
.pulse-dot {
    width: 7px; height: 7px;
    background: #00ffaa;
    border-radius: 50%;
    box-shadow: 0 0 8px #00ffaa;
    animation: pulse 1.8s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.3; transform: scale(0.7); }
}

/* === SECTION LABELS === */
.section-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.35em;
    color: #00ffaa;
    text-transform: uppercase;
    opacity: 0.6;
    margin-bottom: 4px;
}
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.9rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #e8f0f8;
    margin-bottom: 1rem;
    text-transform: uppercase;
}

/* === PANEL === */
.panel {
    background: rgba(10, 16, 28, 0.8);
    border: 1px solid rgba(0,255,170,0.12);
    border-top: 2px solid rgba(0,255,170,0.35);
    border-radius: 2px;
    padding: 1.4rem 1.6rem;
    position: relative;
    backdrop-filter: blur(4px);
    margin-bottom: 1.2rem;
}
.panel::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: linear-gradient(135deg, rgba(0,255,170,0.02) 0%, transparent 50%);
    pointer-events: none;
    border-radius: 2px;
}
.panel-corner {
    position: absolute;
    bottom: 6px; right: 8px;
    width: 12px; height: 12px;
    border-right: 1px solid rgba(0,255,170,0.3);
    border-bottom: 1px solid rgba(0,255,170,0.3);
}

/* === STAT BOXES === */
.stat-box {
    flex: 1;
    background: rgba(10,16,28,0.8);
    border: 1px solid rgba(0,255,170,0.1);
    border-left: 3px solid rgba(0,255,170,0.5);
    padding: 0.9rem 1.1rem;
    border-radius: 2px;
}
.stat-box.red   { border-left-color: #ff3a5c; }
.stat-box.amber { border-left-color: #ffa500; }
.stat-box.cyan  { border-left-color: #00d4ff; }
.stat-num {
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: #fff;
    line-height: 1;
}
.stat-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.2em;
    color: rgba(200,216,232,0.45);
    margin-top: 4px;
    text-transform: uppercase;
}

/* === HOST RISK TABLE === */
.host-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.65rem 0.9rem;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
}
.host-row:last-child { border-bottom: none; }
.host-name { flex: 1; color: #c8d8e8; }
.host-score {
    font-family: 'Syne', sans-serif;
    font-size: 0.9rem;
    font-weight: 700;
    width: 48px;
    text-align: right;
}
.host-score.high   { color: #ff3a5c; }
.host-score.medium { color: #ffa500; }
.host-score.low    { color: #00ffaa; }
.host-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.15em;
    padding: 3px 8px;
    border-radius: 2px;
    width: 62px;
    text-align: center;
}
.host-badge.high   { background: rgba(255,58,92,0.15);  color: #ff3a5c; border: 1px solid rgba(255,58,92,0.35); }
.host-badge.medium { background: rgba(255,165,0,0.15);  color: #ffa500; border: 1px solid rgba(255,165,0,0.35); }
.host-badge.low    { background: rgba(0,255,170,0.08);  color: #00ffaa; border: 1px solid rgba(0,255,170,0.3); }

/* === EXPLANATION TABLE === */
.explain-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.6rem 0.9rem;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.73rem;
}
.explain-row:last-child { border-bottom: none; }
.explain-factor { flex: 2; color: rgba(200,216,232,0.7); }
.explain-val {
    flex: 1;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 0.85rem;
    color: #e8f0f8;
    text-align: center;
}
.explain-contrib {
    flex: 1;
    text-align: right;
    color: #ffa500;
    font-size: 0.7rem;
}

/* === TIMELINE === */
.tl-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.55rem 0.9rem;
    border-bottom: 1px solid rgba(255,255,255,0.03);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
}
.tl-row:last-child { border-bottom: none; }
.tl-dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: #ff3a5c;
    box-shadow: 0 0 6px rgba(255,58,92,0.6);
    flex-shrink: 0;
}
.tl-host { color: #00ffaa; width: 100px; flex-shrink: 0; }
.tl-time { color: rgba(200,216,232,0.4); flex: 1; }

/* === CONTROLS === */
.stSlider > div > div > div { background: rgba(0,255,170,0.3) !important; }
.stSelectbox > div > div {
    background: rgba(10,16,28,0.9) !important;
    border: 1px solid rgba(0,255,170,0.2) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
    color: #c8d8e8 !important;
    border-radius: 2px !important;
}

/* === SEARCH INPUT === */
.stTextInput > div > div > input {
    background: rgba(10,16,28,0.9) !important;
    border: 1px solid rgba(0,255,170,0.2) !important;
    border-radius: 2px !important;
    color: #c8d8e8 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.1em !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(0,255,170,0.5) !important;
    box-shadow: 0 0 8px rgba(0,255,170,0.15) !important;
}

/* === TOGGLE === */
.stToggle > label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    color: rgba(200,216,232,0.6) !important;
}

/* === DOWNLOAD BUTTON === */
.stDownloadButton > button {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.2em !important;
    background: rgba(0,255,170,0.06) !important;
    color: #00ffaa !important;
    border: 1px solid rgba(0,255,170,0.25) !important;
    border-radius: 2px !important;
    padding: 0.5rem 1rem !important;
    margin-top: 0.8rem !important;
    transition: background 0.2s ease !important;
}
.stDownloadButton > button:hover {
    background: rgba(0,255,170,0.12) !important;
    border-color: rgba(0,255,170,0.5) !important;
}

/* === DIVIDER === */
.h-divider {
    border: none;
    border-top: 1px solid rgba(0,255,170,0.08);
    margin: 2rem 0;
}

/* === DATAFRAME === */
.stDataFrame thead th {
    background: rgba(0,255,170,0.07) !important;
    color: #00ffaa !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.15em !important;
    border-bottom: 1px solid rgba(0,255,170,0.25) !important;
}
.stDataFrame tbody td {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.75rem !important;
    color: #b0c8d8 !important;
    border-bottom: 1px solid rgba(255,255,255,0.04) !important;
}
</style>
""", unsafe_allow_html=True)


# ── DATA ─────────────────────────────────────────────────────────────────────
risk_dict = get_risk_scores()
hosts = list(risk_dict.keys())

with open(r"C:\live_logs\anomaly_history.json", "r") as f:
    history = json.load(f)

def risk_level(score):
    if score < 2:   return "low",    "#00ffaa"
    elif score < 4: return "medium", "#ffa500"
    else:           return "high",   "#ff3a5c"

now = datetime.now()
max_risk  = max(risk_dict.values())
high_hosts = sum(1 for s in risk_dict.values() if risk_level(s)[0] == "high")
total_anomalies = sum(len(v) for v in history.values())


# ── HEADER ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="apt-header">
  <div>
    <div class="apt-title"><span>APT</span> // LIVE RISK MONITOR</div>
    <div class="apt-subtitle">REAL-TIME HOST THREAT ASSESSMENT SYSTEM &nbsp;·&nbsp; v2.1.0</div>
  </div>
  <div class="status-pill">
    <div class="pulse-dot"></div>
    LIVE MONITORING
  </div>
</div>
""", unsafe_allow_html=True)


# ── CONTROLS ─────────────────────────────────────────────────────────────────
ctrl1, ctrl2, ctrl3 = st.columns([1, 1, 2])
with ctrl1:
    refresh_interval = st.slider("Refresh Interval (s)", 2, 30, 5)
with ctrl2:
    history_length = st.slider("Trend History Length", 5, 50, 20)


# ── STAT ROW ─────────────────────────────────────────────────────────────────
s1, s2, s3, s4 = st.columns(4)
with s1:
    st.markdown(f"""<div class="stat-box red">
        <div class="stat-num">{high_hosts}</div>
        <div class="stat-label">High-Risk Hosts</div>
    </div>""", unsafe_allow_html=True)
with s2:
    st.markdown(f"""<div class="stat-box amber">
        <div class="stat-num">{len(hosts)}</div>
        <div class="stat-label">Monitored Hosts</div>
    </div>""", unsafe_allow_html=True)
with s3:
    st.markdown(f"""<div class="stat-box cyan">
        <div class="stat-num">{total_anomalies}</div>
        <div class="stat-label">Total Anomalies Logged</div>
    </div>""", unsafe_allow_html=True)
with s4:
    level_str, _ = risk_level(max_risk)
    st.markdown(f"""<div class="stat-box">
        <div class="stat-num">{max_risk:.2f}</div>
        <div class="stat-label">Peak Network Risk</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<hr class='h-divider'>", unsafe_allow_html=True)


# ── ROW 1: HOST TABLE + GAUGE ─────────────────────────────────────────────────
col_table, col_gauge = st.columns([1, 1])

with col_table:
    st.markdown("""
    <div class="panel">
      <div class="section-label">Host Telemetry</div>
      <div class="section-title">Host Risk Table</div>
    """, unsafe_allow_html=True)

    rows_html = ""
    for host, score in sorted(risk_dict.items(), key=lambda x: -x[1]):
        lvl, _ = risk_level(score)
        rows_html += f"""
        <div class="host-row">
          <div class="host-name">{host}</div>
          <div class="host-score {lvl}">{score:.2f}</div>
          <div class="host-badge {lvl}">{lvl.upper()}</div>
        </div>"""
    st.markdown(rows_html + "<div class='panel-corner'></div></div>", unsafe_allow_html=True)

with col_gauge:
    st.markdown("""
    <div class="panel" style="padding-bottom:0.5rem">
      <div class="section-label">Network Threat Level</div>
      <div class="section-title">Aggregate Risk Gauge</div>
    """, unsafe_allow_html=True)

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=max_risk,
        number={'font': {'family': 'Syne', 'color': '#e8f0f8', 'size': 36}},
        gauge={
            'axis': {
                'range': [0, 10],
                'tickcolor': 'rgba(200,216,232,0.3)',
                'tickfont': {'family': 'JetBrains Mono', 'size': 9, 'color': 'rgba(200,216,232,0.4)'},
            },
            'bar': {'color': '#ff3a5c', 'thickness': 0.25},
            'bgcolor': 'rgba(0,0,0,0)',
            'borderwidth': 0,
            'steps': [
                {'range': [0, 2],  'color': 'rgba(0,255,170,0.15)'},
                {'range': [2, 4],  'color': 'rgba(255,165,0,0.15)'},
                {'range': [4, 10], 'color': 'rgba(255,58,92,0.15)'},
            ],
            'threshold': {
                'line': {'color': '#ff3a5c', 'width': 2},
                'thickness': 0.75,
                'value': max_risk
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': '#c8d8e8'},
        margin=dict(t=20, b=10, l=20, r=20),
        height=240
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<hr class='h-divider'>", unsafe_allow_html=True)


# ── ROW 2: RISK EXPLANATION ───────────────────────────────────────────────────
col_sel, col_exp = st.columns([1, 2])

with col_sel:
    st.markdown("""
    <div class="panel">
      <div class="section-label">Host Selection</div>
      <div class="section-title">Analyse Host</div>
    """, unsafe_allow_html=True)
    selected_host = st.selectbox("", hosts, label_visibility="collapsed")

    score = risk_dict[selected_host]
    lvl, color = risk_level(score)
    st.markdown(f"""
    <div style="margin-top:1rem;text-align:center">
      <div style="font-family:'Syne',sans-serif;font-size:2.8rem;font-weight:800;
                  color:{color};text-shadow:0 0 20px {color}88;line-height:1">
        {score:.2f}
      </div>
      <div class="host-badge {lvl}" style="display:inline-block;margin-top:8px">
        {lvl.upper()} RISK
      </div>
    </div>
    <div class='panel-corner'></div></div>
    """, unsafe_allow_html=True)

with col_exp:
    timestamps = history.get(selected_host, [])
    anomaly_count = len(timestamps)
    recent_count = 0
    persistence_days = set()
    for ts in timestamps:
        t = datetime.fromisoformat(ts)
        if (now - t).total_seconds() < 3600:
            recent_count += 1
        persistence_days.add(t.date())
    persistence_score = len(persistence_days)

    factors = [
        ("Total Anomalies Detected",   anomaly_count,      anomaly_count),
        ("Recent Anomalies (last 1hr)", recent_count,      recent_count * 2),
        ("Persistence (days active)",   persistence_score, persistence_score),
    ]
    max_contrib = max(f[2] for f in factors) or 1

    st.markdown("""
    <div class="panel">
      <div class="section-label">Explainability</div>
      <div class="section-title">Risk Factor Breakdown</div>
    """, unsafe_allow_html=True)

    rows_html = ""
    for factor, val, contrib in factors:
        bar_pct = (contrib / max_contrib) * 100
        rows_html += f"""
        <div class="explain-row">
          <div class="explain-factor">{factor}</div>
          <div class="explain-val">{val}</div>
          <div style="flex:2">
            <div style="height:4px;background:rgba(255,255,255,0.06);border-radius:2px;overflow:hidden">
              <div style="width:{bar_pct:.0f}%;height:100%;background:linear-gradient(90deg,#ffa500,#ff6b2b);
                          box-shadow:0 0 6px rgba(255,165,0,0.4);border-radius:2px"></div>
            </div>
          </div>
          <div class="explain-contrib">+{contrib}</div>
        </div>"""
    st.markdown(rows_html + "<div class='panel-corner'></div></div>", unsafe_allow_html=True)

st.markdown("<hr class='h-divider'>", unsafe_allow_html=True)


# ── ATTACK TIMELINE ───────────────────────────────────────────────────────────
st.markdown("""
<div class="panel">
  <div class="section-label">Temporal Intelligence</div>
  <div class="section-title">Attack Event Timeline</div>
""", unsafe_allow_html=True)

timeline = []
for host, times in history.items():
    for t in times:
        timeline.append({"Host": host, "Timestamp": t})

timeline_df = pd.DataFrame(timeline) if timeline else pd.DataFrame(columns=["Host", "Timestamp"])
if not timeline_df.empty:
    timeline_df = timeline_df.sort_values("Timestamp", ascending=False)

if timeline_df.empty:
    st.markdown("""
    <div style='text-align:center;padding:2rem 0;'>
      <div style='font-family:Syne,sans-serif;font-size:1.1rem;font-weight:700;
                  color:rgba(0,255,170,0.4);letter-spacing:0.2em'>◈ NO ATTACKS DETECTED</div>
      <div style='font-family:JetBrains Mono,monospace;font-size:0.65rem;
                  color:rgba(200,216,232,0.25);letter-spacing:0.2em;margin-top:6px'>
        SYSTEM NOMINAL — AWAITING EVENTS
      </div>
    </div>
    <div class='panel-corner'></div></div>
    """, unsafe_allow_html=True)
else:
    # Filter by search
    filtered_df = timeline_df
    search = ""

    # Toolbar icons (download, search, fullscreen) are built into st.dataframe
    st.dataframe(filtered_df if search else timeline_df, use_container_width=True, height=320)


# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style='margin-top:3rem;padding-top:1rem;border-top:1px solid rgba(0,255,170,0.07);
            display:flex;justify-content:space-between;align-items:center;
            font-family:JetBrains Mono,monospace;font-size:0.6rem;
            letter-spacing:0.2em;color:rgba(200,216,232,0.2);'>
  <span>APT DETECTION SYSTEM // LIVE RISK MODULE</span>
  <span>AUTO-REFRESH · {refresh_interval}s INTERVAL</span>
</div>
""", unsafe_allow_html=True)

# ── AUTO REFRESH ──────────────────────────────────────────────────────────────
st.markdown(f"<p style='font-family:JetBrains Mono,monospace;font-size:0.6rem;"
            f"color:rgba(200,216,232,0.2);letter-spacing:0.2em;margin-top:0.5rem'>"
            f"NEXT REFRESH IN {refresh_interval}s</p>", unsafe_allow_html=True)

import time
time.sleep(refresh_interval)
st.rerun()