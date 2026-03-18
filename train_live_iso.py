import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import glob
import os

# -------------------- CONFIG --------------------
live_logs_folder = r"C:\live_logs"
model_save_path = r"C:\Users\R Sneha\OneDrive\Desktop\APT_Detection\models\iso_forest_live.pkl"
# ------------------------------------------------

# 1️⃣ Load all live CSVs for training (optional: combine to get more data)
csv_files = glob.glob(os.path.join(live_logs_folder, "*_live.csv"))
dfs = []
for f in csv_files:
    df = pd.read_csv(f)
    
    # Timestamp handling
    if 'TimeCreated' in df.columns:
        time_col = 'TimeCreated'
    elif 'TimeStamp' in df.columns:
        time_col = 'TimeStamp'
    elif 'Date and Time' in df.columns:
        time_col = 'Date and Time'
    else:
        continue  # skip files without timestamps
    
    df[time_col] = pd.to_datetime(df[time_col], errors='coerce')
    df['time_s'] = (df[time_col] - df[time_col].min()).dt.total_seconds()
    
    # Handle 'arguments'
    possible_args_cols = ['arguments', 'Arguments', 'CmdLine', 'Message']
    for col in possible_args_cols:
        if col in df.columns:
            df['arguments'] = df[col].astype(str)
            break
    else:
        df['arguments'] = ""

    # Handle other expected columns
    expected_cols = ['Image', 'ProcessId', 'ParentImage', 'LevelDisplayName', 'ProviderName', 'Message']
    for col in expected_cols:
        if col not in df.columns:
            df[col] = ""

    # Convert text to numeric features (lengths)
    df['arguments_len'] = df['arguments'].str.len()
    df['Message_len'] = df['Message'].str.len()
    df['ProviderName_len'] = df['ProviderName'].str.len()
    df['LevelDisplayName_len'] = df['LevelDisplayName'].str.len()

    dfs.append(df)

# Combine all data
train_df = pd.concat(dfs, ignore_index=True)

# 2️⃣ Prepare features for Isolation Forest
feature_cols = ['time_s', 'arguments_len', 'Message_len', 'ProviderName_len', 'LevelDisplayName_len']
X_train = train_df[feature_cols].fillna(0)

# 3️⃣ Train Isolation Forest
model = IsolationForest(n_estimators=100, contamination=0.01, random_state=42)
model.fit(X_train)

# 4️⃣ Save model
os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
joblib.dump(model, model_save_path)
print(f"[+] New Isolation Forest trained and saved to {model_save_path}")