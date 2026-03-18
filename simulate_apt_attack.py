import json
import time
from datetime import datetime
import os

file_path = r"C:\live_logs\anomaly_history.json"
hosts = ["Finance-PC", "HR-PC", "WebServer", "TestHost"]

print("Simulating APT attack...")

while True:
    try:
        # Load existing data if file exists
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                try:
                    data = json.load(f)
                except:
                    data = {}
        else:
            data = {}

        # Add anomaly timestamps
        for host in hosts:
            if host not in data:
                data[host] = []

            data[host].append(datetime.now().isoformat())

        # Save back to JSON
        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)

        print("Injected anomalies at", datetime.now())

    except Exception as e:
        print("Error:", e)

    time.sleep(5)