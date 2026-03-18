import streamlit as st
import pandas as pd

st.set_page_config(layout="wide")

st.title("🚨 Explainable APT Detection Dashboard")

# Load results
df = pd.read_csv("results/anomaly_output.csv")
features = pd.read_csv("results/top_feature_contributions.csv")

# -------------------------
# PANEL 1: APT RISK SCORE
# -------------------------
st.subheader("🟥 APT Risk Score")

latest_score = df['anomaly_score'].iloc[-1]

if latest_score < -0.1:
    level = "LOW"
elif latest_score < 0.1:
    level = "MEDIUM"
else:
    level = "HIGH"

st.metric("Current Host Risk", f"{latest_score:.3f}", level)

# -------------------------
# PANEL 2: ANOMALY OVER TIME
# -------------------------
st.subheader("📈 Anomaly Score Over Time")
st.line_chart(df['anomaly_score'])

# -------------------------
# PANEL 3: PERSISTENT ANOMALIES (APT LOGIC)
# -------------------------
st.subheader("⏱ Persistent Anomalous Processes")

threshold = df['anomaly_score'].quantile(0.1)  # bottom 10%

persistent = (
    df[df['anomaly_score'] <= threshold]
    .groupby('ProcessName')
    .size()
    .reset_index(name='anomalous_occurrences')
    .sort_values(by='anomalous_occurrences', ascending=False)
)

if persistent.empty:
    st.write("No persistent anomalous behavior detected.")
else:
    st.write("Processes repeatedly exhibiting anomalous behavior:")
    st.dataframe(persistent.head(10))

# -------------------------
# PANEL 4: FEATURE CONTRIBUTION
# -------------------------
st.subheader("🧠 Top Contributing Features")
st.dataframe(features.head(10))

# -------------------------
# PANEL 5: TOP SUSPICIOUS EVENTS
# -------------------------
st.subheader("🧩 Top Suspicious Events")

top_anomalies = df.sort_values(by="anomaly_score").head(5)
st.dataframe(
    top_anomalies[['ProcessName', 'ParentProcessName', 'anomaly_score']]
)

# -------------------------
# PANEL 6: GROUPED SUSPICIOUS PROCESSES
# -------------------------
st.subheader("🧩 Suspicious Processes (Grouped)")

grouped = (
    df[df['is_anomaly'] == 1]
    .groupby('ProcessName')
    .agg({
        'anomaly_score': 'mean',
        'ProcessID': 'count'
    })
    .rename(columns={'ProcessID': 'occurrences'})
    .sort_values(by='anomaly_score')
)

st.dataframe(grouped.head(10))

# -------------------------
# PANEL 7: SHAP VISUALS (TOGGLE)
# -------------------------
with st.expander("📊 Explainability (SHAP Visuals)"):
    st.image(
        "shap_summary_plot_NLP.png",
        caption="Global feature importance (model-wide behavior)"
    )
    st.image(
        "shap_waterfall_plot_NLP.png",
        caption="Local explanation for most anomalous event"
    )
