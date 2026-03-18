import pandas as pd
import joblib
import os
import time
import glob
import json

from collections import defaultdict, deque
from datetime import datetime, timedelta

# -------------------- PERSISTENCE LOGIC --------------------
# Store anomalies per host (last 50 events per host)
anomaly_history = defaultdict(lambda: deque(maxlen=50))

# Parameters
PERSISTENCE_WINDOW_MINUTES = 10
PERSISTENCE_THRESHOLD = 3
ANOMALY_JSON_FILE = r"C:\live_logs\anomaly_history.json"  # path to save anomaly history
JSON_SAVE_INTERVAL = 300  # seconds (5 minutes)

# Load previous anomaly history if exists
if os.path.exists(ANOMALY_JSON_FILE):
    try:
        with open(ANOMALY_JSON_FILE, "r") as f:
            data = json.load(f)
            for host, timestamps in data.items():
                anomaly_history[host] = deque([datetime.fromisoformat(ts) for ts in timestamps], maxlen=50)
        print("[+] Loaded previous anomaly history from JSON")
    except Exception as e:
        print(f"[!] Failed to load JSON: {e}")

def record_anomaly(host, event_type="generic"):
    """Record a new anomaly for the host and print immediately"""
    now = datetime.now()
    anomaly_history[host].append(now)
    print(f"[+] Anomaly recorded for host: {host} at {now.strftime('%Y-%m-%d %H:%M:%S')} "
          f"(Total recent: {len(anomaly_history[host])})")

def check_persistence(host):
    """Check if host has persistent anomalies in the last PERSISTENCE_WINDOW_MINUTES"""
    now = datetime.now()
    window_start = now - timedelta(minutes=PERSISTENCE_WINDOW_MINUTES)
    recent = [t for t in anomaly_history[host] if t >= window_start]
    if len(recent) >= PERSISTENCE_THRESHOLD:
        print(f"[⚠️] Persistent anomaly detected on {host}! "
              f"({len(recent)} anomalies in last {PERSISTENCE_WINDOW_MINUTES} mins)")
        return True
    return False

def save_anomaly_history():
    """Save current anomaly history to JSON"""
    data_to_save = {host: [t.isoformat() for t in ts] for host, ts in anomaly_history.items()}
    try:
        with open(ANOMALY_JSON_FILE, "w") as f:
            json.dump(data_to_save, f)
        print("[+] Anomaly history saved to JSON")
    except Exception as e:
        print(f"[!] Failed to save anomaly history: {e}")
# ------------------------------------------------------------

# -------------------- CONFIG --------------------
live_logs_folder = r"C:\live_logs"
model_path = r"C:\Users\R Sneha\OneDrive\Desktop\APT_Detection\models\iso_forest_live.pkl"
poll_interval = 60  # seconds
# ------------------------------------------------

# Load trained Isolation Forest
print("[*] Loading trained live log model...")
model = joblib.load(model_path)
print("[+] Model loaded successfully")

# Helper function to process a single CSV
def process_csv(live_csv_path):
    predicted_csv_path = live_csv_path.replace(".csv", "_predicted.csv")
    
    # Load live CSV
    df = pd.read_csv(live_csv_path)
    
    # Determine new rows (rows not in predicted CSV yet)
    if os.path.exists(predicted_csv_path):
        pred_df = pd.read_csv(predicted_csv_path)
        new_rows = ~df['Id'].isin(pred_df['Id'])
        df_new = df[new_rows].copy()
        if df_new.empty:
            print(f"No new rows to process in {live_csv_path}")
            return
    else:
        df_new = df.copy()  # first run: all rows are new
    
    print(f"Processing {len(df_new)} new rows from {live_csv_path}")
    
    # Timestamp handling
    if 'TimeCreated' in df_new.columns:
        time_col = 'TimeCreated'
    elif 'TimeStamp' in df_new.columns:
        time_col = 'TimeStamp'
    elif 'Date and Time' in df_new.columns:
        time_col = 'Date and Time'
    else:
        raise KeyError("No timestamp column found in live logs")
    
    df_new[time_col] = pd.to_datetime(df_new[time_col], errors='coerce')
    df_new['time_s'] = (df_new[time_col] - df_new[time_col].min()).dt.total_seconds()
    
    # Handle 'arguments'
    possible_args_cols = ['arguments', 'Arguments', 'CmdLine', 'Message']
    for col in possible_args_cols:
        if col in df_new.columns:
            df_new['arguments'] = df_new[col].astype(str)
            break
    else:
        df_new['arguments'] = ""
    
    # Convert text to numeric lengths
    df_new['arguments_len'] = df_new['arguments'].str.len()
    df_new['Message_len'] = df_new['Message'].str.len() if 'Message' in df_new.columns else 0
    df_new['ProviderName_len'] = df_new['ProviderName'].str.len() if 'ProviderName' in df_new.columns else 0
    df_new['LevelDisplayName_len'] = df_new['LevelDisplayName'].str.len() if 'LevelDisplayName' in df_new.columns else 0
    
    # Prepare features for model
    feature_cols = ['time_s', 'arguments_len', 'Message_len', 'ProviderName_len', 'LevelDisplayName_len']
    X = df_new[feature_cols].fillna(0)
    
    # Predict
    df_new['APT_Prediction'] = model.predict(X)
    
    # ------------------ PHASE 3: PERSISTENCE CHECK ------------------
    for idx, row in df_new.iterrows():
        if row['APT_Prediction'] == -1:  # assuming -1 = anomaly
            detected_host = row['Computer'] if 'Computer' in row else f"Host_{idx}"
            record_anomaly(detected_host, event_type="APT")
            check_persistence(detected_host)
    # ---------------------------------------------------------------
    
    # Append or create predicted CSV
    if os.path.exists(predicted_csv_path):
        df_new.to_csv(predicted_csv_path, mode='a', header=False, index=False)
    else:
        df_new.to_csv(predicted_csv_path, index=False)
    
    print(f"[+] Predictions updated in {predicted_csv_path}")

# Main loop: run indefinitely
print("[*] Starting near real-time APT detection (Ctrl+C to stop)")
last_json_save = time.time()
try:
    while True:
        csv_files = glob.glob(os.path.join(live_logs_folder, "*_live.csv"))
        for csv_file in csv_files:
            process_csv(csv_file)
        
        # Auto-save anomaly history every JSON_SAVE_INTERVAL seconds
        if time.time() - last_json_save > JSON_SAVE_INTERVAL:
            save_anomaly_history()
            last_json_save = time.time()
        
        print(f"[*] Sleeping for {poll_interval} seconds...")
        time.sleep(poll_interval)

except KeyboardInterrupt:
    print("\n[*] Real-time detection stopped by user")
    save_anomaly_history()  # save one last time on exit