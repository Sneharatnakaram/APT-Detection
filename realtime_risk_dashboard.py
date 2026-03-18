# realtime_risk_dashboard.py

import streamlit as st
import pandas as pd
from collections import deque
from risk_scoring import get_risk_scores
import json
from datetime import datetime
import plotly.graph_objects as go
import os

# -----------------------------
# Streamlit Page Setup
# -----------------------------
st.set_page_config(page_title="APT Risk Monitoring Dashboard", layout="wide")

st.title("🛡️ Real-Time Host Risk Monitoring Dashboard")

# -----------------------------
# User Controls
# -----------------------------
refresh_interval = st.slider("Refresh interval (seconds)", 2, 30, 5)
history_length = st.slider("Trend History Length", 5, 50, 20)

# -----------------------------
# Get Risk Scores
# -----------------------------
risk_dict = get_risk_scores()

hosts = list(risk_dict.keys())

# -----------------------------
# Risk Level Helper
# -----------------------------
def risk_level(score):

    if score < 2:
        return "Low", "#90ee90"

    elif score < 4:
        return "Medium", "#ffd700"

    else:
        return "High", "#ff4c4c"


# -----------------------------
# HOST RISK TABLE
# -----------------------------
st.subheader("🖥 Host Risk Table")

df_table = pd.DataFrame({
    "Host": hosts,
    "Risk Score": list(risk_dict.values()),
    "Risk Level": [risk_level(s)[0] for s in risk_dict.values()]
})

def color_risk(val):
    _, color = risk_level(val)
    return f'background-color: {color}'

st.dataframe(df_table.style.applymap(color_risk, subset=["Risk Score"]))


# -----------------------------
# RISK EXPLANATION
# -----------------------------
st.markdown("---")
st.subheader("🧠 Risk Explanation")

selected_host = st.selectbox("Select Host", hosts)

with open(r"C:\live_logs\anomaly_history.json", "r") as f:
    history = json.load(f)

timestamps = history.get(selected_host, [])

anomaly_count = len(timestamps)

recent_count = 0
persistence_days = set()

now = datetime.now()

for ts in timestamps:

    t = datetime.fromisoformat(ts)

    if (now - t).total_seconds() < 3600:
        recent_count += 1

    persistence_days.add(t.date())

persistence_score = len(persistence_days)

explain_df = pd.DataFrame({

    "Factor": [
        "Total Anomalies",
        "Recent Anomalies (1hr)",
        "Persistence Days"
    ],

    "Value": [
        anomaly_count,
        recent_count,
        persistence_score
    ],

    "Risk Contribution": [
        anomaly_count,
        recent_count * 2,
        persistence_score
    ]
})

st.table(explain_df)

st.write("Final Risk Score:", risk_dict[selected_host])


# -----------------------------
# THREAT LEVEL GAUGE
# -----------------------------
st.markdown("---")
st.subheader("🚨 Network Threat Level")

max_risk = max(risk_dict.values())

fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=max_risk,
        title={'text': "Threat Level"},
        gauge={
            'axis': {'range': [0, 10]},
            'bar': {'color': "red"},
            'steps': [
                {'range': [0, 3], 'color': "green"},
                {'range': [3, 6], 'color': "yellow"},
                {'range': [6, 10], 'color': "red"}
            ],
        }
    )
)

st.plotly_chart(fig, use_container_width=True)


# -----------------------------
# ATTACK TIMELINE
# -----------------------------
st.markdown("---")
st.subheader("📜 Attack Timeline")

timeline = []

for host, times in history.items():

    for t in times:

        timeline.append({
            "Host": host,
            "Timestamp": t
        })

timeline_df = pd.DataFrame(timeline)

timeline_df = timeline_df.sort_values("Timestamp", ascending=False)

st.dataframe(timeline_df)

# -----------------------------
# Auto Refresh
# -----------------------------
st.caption(f"Dashboard refreshes every {refresh_interval} seconds.")