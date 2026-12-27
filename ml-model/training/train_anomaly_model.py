
import os
import sys
import joblib
import pandas as pd

from sqlalchemy import text
from sklearn.ensemble import IsolationForest

# Project paths
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

BACKEND_PATH = os.path.join(PROJECT_ROOT, "backend")
sys.path.insert(0, BACKEND_PATH)

from database import engine

# Fetch machine energy readings
query = """
SELECT
    machine_id,
    voltage,
    current,
    power_kw,
    energy_kwh,
    timestamp
FROM energy_readings
WHERE machine_id = 1
AND DATE(timestamp) = '2026-12-01'
ORDER BY timestamp ASC
"""

with engine.connect() as connection:
    df = pd.read_sql(text(query), connection)

if len(df) < 20:
    raise ValueError("Not enough readings for anomaly detection.")

# Select features
features = [
    "voltage",
    "power_kw",
    "energy_kwh"
]

X = df[features]

# Train Isolation Forest
model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

model.fit(X)

# Detect anomalies in training data
df["anomaly"] = model.predict(X)

df["anomaly_status"] = df["anomaly"].map({
    1: "Normal",
    -1: "Anomaly"
})

# Display results
anomaly_count = (df["anomaly"] == -1).sum()
normal_count = (df["anomaly"] == 1).sum()

print("\nAnomaly Detection Model Training Completed!")

print(f"Total readings: {len(df)}")
print(f"Normal readings: {normal_count}")
print(f"Anomalies detected: {anomaly_count}")

print("\nDetected Anomalies:")

print(
    df[df["anomaly"] == -1][
        ["timestamp", "power_kw", "anomaly_status"]
    ].to_string(index=False)
)

# Save model
MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "ml-model",
    "saved_models",
    "anomaly_model.pkl"
)

os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

joblib.dump(
    {
        "model": model,
        "features": features
    },
    MODEL_PATH
)

print(f"\nAnomaly model saved at: {MODEL_PATH}")
