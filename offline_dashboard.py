import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    layout="wide",
    page_title="APT // THREAT MONITOR",
    page_icon="⚠",
    initial_sidebar_state="collapsed"
)

# ── THEME INJECTION ──────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500&family=Exo+2:wght@300;400;500;600;700&family=Syne:wght@600;700;800&display=swap');

/* === BASE === */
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

/* === HIDE STREAMLIT CHROME === */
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
    bottom: -1px;
    left: 0;
    width: 200px;
    height: 1px;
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

/* === PANEL / CARD === */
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

/* === RISK SCORE DISPLAY === */
.risk-block {
    display: flex;
    align-items: center;
    gap: 2rem;
    padding: 1rem 0;
}
.risk-score-num {
    font-family: 'Syne', sans-serif;
    font-size: 3.2rem;
    font-weight: 900;
    line-height: 1;
    letter-spacing: -0.02em;
}
.risk-score-num.high  { color: #ff3a5c; text-shadow: 0 0 20px rgba(255,58,92,0.5); }
.risk-score-num.medium{ color: #ffa500; text-shadow: 0 0 20px rgba(255,165,0,0.5); }
.risk-score-num.low   { color: #00ffaa; text-shadow: 0 0 20px rgba(0,255,170,0.5); }

.risk-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.25em;
    padding: 4px 12px;
    border-radius: 2px;
    margin-top: 6px;
    font-weight: bold;
}
.risk-badge.high   { background: rgba(255,58,92,0.15); color: #ff3a5c; border: 1px solid rgba(255,58,92,0.4); }
.risk-badge.medium { background: rgba(255,165,0,0.15); color: #ffa500; border: 1px solid rgba(255,165,0,0.4); }
.risk-badge.low    { background: rgba(0,255,170,0.10); color: #00ffaa; border: 1px solid rgba(0,255,170,0.35); }

.risk-bar-wrap {
    flex: 1;
}
.risk-bar-track {
    height: 6px;
    background: rgba(255,255,255,0.05);
    border-radius: 3px;
    overflow: hidden;
    margin-bottom: 8px;
}
.risk-bar-fill {
    height: 100%;
    border-radius: 3px;
    transition: width 0.6s ease;
}
.risk-bar-fill.high   { background: linear-gradient(90deg, #ff3a5c, #ff6b6b); box-shadow: 0 0 10px rgba(255,58,92,0.6); }
.risk-bar-fill.medium { background: linear-gradient(90deg, #ffa500, #ffcc44); box-shadow: 0 0 10px rgba(255,165,0,0.6); }
.risk-bar-fill.low    { background: linear-gradient(90deg, #00ffaa, #00cc88); box-shadow: 0 0 10px rgba(0,255,170,0.5); }

.risk-bar-labels {
    display: flex;
    justify-content: space-between;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    color: rgba(200,216,232,0.3);
    letter-spacing: 0.1em;
}

/* === STAT BOXES === */
.stat-row { display: flex; gap: 1rem; margin-bottom: 1.2rem; }
.stat-box {
    flex: 1;
    background: rgba(10,16,28,0.8);
    border: 1px solid rgba(0,255,170,0.1);
    border-left: 3px solid rgba(0,255,170,0.5);
    padding: 0.9rem 1.1rem;
    border-radius: 2px;
}
.stat-box.red  { border-left-color: #ff3a5c; }
.stat-box.amber{ border-left-color: #ffa500; }
.stat-box.cyan { border-left-color: #00d4ff; }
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

/* === TABLES === */
.stDataFrame {
    border: 1px solid rgba(0,255,170,0.12) !important;
    border-radius: 2px !important;
}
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
.stDataFrame tbody tr:hover td {
    background: rgba(0,255,170,0.04) !important;
    color: #e0f0e8 !important;
}

/* === CHART OVERRIDE === */
[data-testid="stArrowVegaLiteChart"] {
    border: 1px solid rgba(0,255,170,0.1) !important;
    border-radius: 2px !important;
    background: rgba(6,8,16,0.9) !important;
    padding: 1rem !important;
}

/* === EXPANDER === */
details[open] summary, summary {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.15em !important;
    color: #00ffaa !important;
    background: rgba(0,255,170,0.04) !important;
    border: 1px solid rgba(0,255,170,0.15) !important;
    border-radius: 2px !important;
    padding: 0.7rem 1rem !important;
}

/* === DIVIDER === */
.h-divider {
    border: none;
    border-top: 1px solid rgba(0,255,170,0.08);
    margin: 2rem 0;
}

/* === THREAT ITEM === */
.threat-item {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.7rem 0.9rem;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
}
.threat-item:last-child { border-bottom: none; }
.threat-rank {
    width: 22px; height: 22px;
    display: flex; align-items: center; justify-content: center;
    background: rgba(255,58,92,0.15);
    color: #ff3a5c;
    border: 1px solid rgba(255,58,92,0.3);
    border-radius: 2px;
    font-size: 0.65rem;
    font-weight: bold;
    flex-shrink: 0;
}
.threat-proc { flex: 1; color: #c8d8e8; }
.threat-parent { flex: 1; color: rgba(200,216,232,0.45); font-size: 0.68rem; }
.threat-score {
    font-family: 'Syne', sans-serif;
    font-size: 0.8rem;
    font-weight: 700;
    color: #ff3a5c;
}

/* === PROCESS BAR === */
.proc-row {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    padding: 0.5rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.03);
}
.proc-name {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #c8d8e8;
    width: 180px;
    flex-shrink: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.proc-bar-wrap { flex: 1; }
.proc-bar-bg {
    height: 5px;
    background: rgba(255,255,255,0.06);
    border-radius: 3px;
    overflow: hidden;
}
.proc-bar-fg {
    height: 100%;
    border-radius: 3px;
    background: linear-gradient(90deg, #ffa500, #ff6b2b);
    box-shadow: 0 0 6px rgba(255,165,0,0.5);
}
.proc-count {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    color: #ffa500;
    width: 28px;
    text-align: right;
    flex-shrink: 0;
}
</style>
""", unsafe_allow_html=True)


# ── LOAD DATA ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("results/anomaly_output.csv")
    features = pd.read_csv("results/top_feature_contributions.csv")
    return df, features

df, features = load_data()

latest_score = df['anomaly_score'].iloc[-1]
if latest_score < -0.1:
    level = "low"
elif latest_score < 0.1:
    level = "medium"
else:
    level = "high"

total_events     = len(df)
anomaly_count    = int(df['is_anomaly'].sum()) if 'is_anomaly' in df.columns else 0
unique_processes = df['ProcessName'].nunique() if 'ProcessName' in df.columns else 0
anomaly_pct      = (anomaly_count / total_events * 100) if total_events else 0


# ── HEADER ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="apt-header">
  <div>
    <div class="apt-title"><span>APT</span> // THREAT MONITOR</div>
    <div class="apt-subtitle">EXPLAINABLE ANOMALY DETECTION SYSTEM &nbsp;·&nbsp; v2.1.0</div>
  </div>
  <div class="status-pill">
    ◈ &nbsp;DATASET ANALYSIS
  </div>
</div>
""", unsafe_allow_html=True)


# ── STAT ROW ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="stat-box red">
        <div class="stat-num">{anomaly_count}</div>
        <div class="stat-label">Anomalies Detected</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="stat-box amber">
        <div class="stat-num">{total_events:,}</div>
        <div class="stat-label">Total Events</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="stat-box cyan">
        <div class="stat-num">{unique_processes}</div>
        <div class="stat-label">Unique Processes</div>
    </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-num">{anomaly_pct:.1f}%</div>
        <div class="stat-label">Anomaly Rate</div>
    </div>""", unsafe_allow_html=True)


# ── ROW 1: RISK SCORE + ANOMALY TIMELINE ─────────────────────────────────────
col_risk, col_chart = st.columns([1, 2])

with col_risk:
    bar_pct = min(max((latest_score + 1) / 2 * 100, 5), 100)
    st.markdown(f"""
    <div class="panel">
      <div class="section-label">Host Threat Level</div>
      <div class="section-title">APT Risk Score</div>
      <div class="risk-block">
        <div>
          <div class="risk-score-num {level}">{latest_score:.3f}</div>
          <div class="risk-badge {level}">{'⚠ ' if level=='high' else ''}{level.upper()} RISK</div>
        </div>
        <div class="risk-bar-wrap">
          <div class="risk-bar-track">
            <div class="risk-bar-fill {level}" style="width:{bar_pct:.1f}%"></div>
          </div>
          <div class="risk-bar-labels">
            <span>BENIGN</span><span>SUSPICIOUS</span><span>THREAT</span>
          </div>
        </div>
      </div>
      <div class="panel-corner"></div>
    </div>
    """, unsafe_allow_html=True)

with col_chart:
    st.markdown("""
    <div class="panel" style="padding-bottom:0.5rem">
      <div class="section-label">Temporal Analysis</div>
      <div class="section-title">Anomaly Score Over Time</div>
    """, unsafe_allow_html=True)

    import altair as alt
    chart_df = df['anomaly_score'].reset_index()
    chart_df.columns = ['index', 'score']

    line = alt.Chart(chart_df).mark_area(
        line={'color': '#00ffaa', 'strokeWidth': 1.5},
        color=alt.Gradient(
            gradient='linear',
            stops=[
                alt.GradientStop(color='rgba(0,255,170,0.3)', offset=0),
                alt.GradientStop(color='rgba(0,255,170,0.0)', offset=1),
            ],
            x1=1, x2=1, y1=1, y2=0
        ),
        interpolate='monotone'
    ).encode(
        x=alt.X('index:Q', axis=alt.Axis(
            title=None, labelColor='rgba(200,216,232,0.4)',
            gridColor='rgba(255,255,255,0.04)', tickColor='transparent',
            labelFont='JetBrains Mono', labelFontSize=9
        )),
        y=alt.Y('score:Q', axis=alt.Axis(
            title=None, labelColor='rgba(200,216,232,0.4)',
            gridColor='rgba(255,255,255,0.04)', tickColor='transparent',
            labelFont='JetBrains Mono', labelFontSize=9
        )),
        tooltip=[alt.Tooltip('index:Q', title='Event'), alt.Tooltip('score:Q', title='Score', format='.4f')]
    ).properties(height=160)

    threshold_line = alt.Chart(pd.DataFrame({'y': [0]})).mark_rule(
        color='rgba(255,58,92,0.5)', strokeDash=[4, 4], strokeWidth=1
    ).encode(y='y:Q')

    st.altair_chart(
        alt.layer(line, threshold_line)
            .configure(background='transparent')
            .configure_view(strokeWidth=0),
        use_container_width=True
    )
    st.markdown("</div>", unsafe_allow_html=True)


st.markdown("<hr class='h-divider'>", unsafe_allow_html=True)


# ── ROW 2: SUSPICIOUS EVENTS + PERSISTENT PROCESSES ──────────────────────────
col_ev, col_proc = st.columns([1, 1])

with col_ev:
    st.markdown("""
    <div class="panel">
      <div class="section-label">Threat Intelligence</div>
      <div class="section-title">Top Suspicious Events</div>
    """, unsafe_allow_html=True)

    top_anomalies = df.sort_values(by="anomaly_score").head(5)
    rows_html = ""
    for i, (_, row) in enumerate(top_anomalies.iterrows(), 1):
        proc   = str(row.get('ProcessName', 'Unknown'))[:28]
        parent = str(row.get('ParentProcessName', '—'))[:24]
        score  = row['anomaly_score']
        rows_html += f"""
        <div class="threat-item">
          <div class="threat-rank">#{i}</div>
          <div class="threat-proc">{proc}</div>
          <div class="threat-parent">↖ {parent}</div>
          <div class="threat-score">{score:.4f}</div>
        </div>"""

    st.markdown(rows_html + "<div class='panel-corner'></div></div>", unsafe_allow_html=True)

with col_proc:
    st.markdown("""
    <div class="panel">
      <div class="section-label">Behavioral Analysis</div>
      <div class="section-title">Persistent Anomalous Processes</div>
    """, unsafe_allow_html=True)

    threshold = df['anomaly_score'].quantile(0.1)
    persistent = (
        df[df['anomaly_score'] <= threshold]
        .groupby('ProcessName').size()
        .reset_index(name='anomalous_occurrences')
        .sort_values(by='anomalous_occurrences', ascending=False)
    )

    if persistent.empty:
        st.markdown("<p style='font-family:Share Tech Mono;font-size:0.75rem;color:rgba(200,216,232,0.4)'>No persistent anomalous behavior detected.</p>", unsafe_allow_html=True)
    else:
        top_p = persistent.head(8)
        max_occ = top_p['anomalous_occurrences'].max()
        rows_html = ""
        for _, row in top_p.iterrows():
            pct = (row['anomalous_occurrences'] / max_occ) * 100
            name = str(row['ProcessName'])[:26]
            rows_html += f"""
            <div class="proc-row">
              <div class="proc-name">{name}</div>
              <div class="proc-bar-wrap">
                <div class="proc-bar-bg">
                  <div class="proc-bar-fg" style="width:{pct:.1f}%"></div>
                </div>
              </div>
              <div class="proc-count">{int(row['anomalous_occurrences'])}</div>
            </div>"""
        st.markdown(rows_html + "<div class='panel-corner'></div></div>", unsafe_allow_html=True)


st.markdown("<hr class='h-divider'>", unsafe_allow_html=True)


# ── ROW 3: GROUPED SUSPICIOUS + FEATURE IMPORTANCE ───────────────────────────
col_grp, col_feat = st.columns([1, 1])

with col_grp:
    st.markdown("""
    <div class="panel">
      <div class="section-label">Process Intelligence</div>
      <div class="section-title">Suspicious Processes — Grouped</div>
    </div>
    """, unsafe_allow_html=True)

    if 'is_anomaly' in df.columns and 'ProcessID' in df.columns:
        grouped = (
            df[df['is_anomaly'] == 1]
            .groupby('ProcessName')
            .agg({'anomaly_score': 'mean', 'ProcessID': 'count'})
            .rename(columns={'ProcessID': 'occurrences'})
            .sort_values(by='anomaly_score')
        )
        st.dataframe(
            grouped.head(10).style
                .format({'anomaly_score': '{:.4f}'})
                .background_gradient(subset=['anomaly_score'], cmap='RdYlGn_r'),
            use_container_width=True, height=280
        )
    else:
        st.info("Grouped anomaly data not available.")

with col_feat:
    st.markdown("""
    <div class="panel">
      <div class="section-label">Model Explainability</div>
      <div class="section-title">Top Contributing Features</div>
    </div>
    """, unsafe_allow_html=True)

    st.dataframe(
        features.head(10),
        use_container_width=True, height=280
    )


st.markdown("<hr class='h-divider'>", unsafe_allow_html=True)


# ── SHAP VISUALS ─────────────────────────────────────────────────────────────
with st.expander("◈  EXPLAINABILITY MODULE — SHAP VISUALIZATIONS"):
    st.markdown("""
    <div style='padding:1rem 0'>
      <div class="section-label">XAI Transparency Layer</div>
    </div>
    """, unsafe_allow_html=True)

    s1, s2 = st.columns(2)
    with s1:
        st.markdown("<div class='section-title' style='font-size:0.75rem;opacity:0.6'>GLOBAL FEATURE IMPORTANCE</div>", unsafe_allow_html=True)
        st.image("shap_summary_plot_NLP.png", use_column_width=True)
    with s2:
        st.markdown("<div class='section-title' style='font-size:0.75rem;opacity:0.6'>LOCAL EXPLANATION — MOST ANOMALOUS EVENT</div>", unsafe_allow_html=True)
        st.image("shap_waterfall_plot_NLP.png", use_column_width=True)


# ── FOOTER ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style='margin-top:3rem;padding-top:1rem;border-top:1px solid rgba(0,255,170,0.07);
            display:flex;justify-content:space-between;align-items:center;
            font-family:Share Tech Mono,monospace;font-size:0.6rem;
            letter-spacing:0.2em;color:rgba(200,216,232,0.2);'>
  <span>APT DETECTION SYSTEM // EXPLAINABLE AI MODULE</span>
  <span>ISOLATION FOREST + SHAP</span>
</div>
""", unsafe_allow_html=True)