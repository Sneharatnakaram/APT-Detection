import json
from datetime import datetime

def get_risk_scores():

    with open(r"C:\live_logs\anomaly_history.json", "r") as f:
        history = json.load(f)

    risk_scores = {}

    for host, timestamps in history.items():

        anomaly_count = len(timestamps)

        now = datetime.now()

        recent_count = 0
        persistence_days = set()

        for ts in timestamps:
            t = datetime.fromisoformat(ts)

            # anomalies in last 1 hour
            if (now - t).total_seconds() < 3600:
                recent_count += 1

            persistence_days.add(t.date())

        persistence_score = len(persistence_days)

        risk = (
            anomaly_count
            + recent_count * 2
            + persistence_score
        )

        risk_scores[host] = risk

    # -------------------------------
    # SOC DASHBOARD DEMO HOSTS
    # -------------------------------
    if "Finance-PC" not in risk_scores:
        risk_scores["Finance-PC"] = 2

    if "HR-PC" not in risk_scores:
        risk_scores["HR-PC"] = 4

    if "WebServer" not in risk_scores:
        risk_scores["WebServer"] = 1

    return risk_scores