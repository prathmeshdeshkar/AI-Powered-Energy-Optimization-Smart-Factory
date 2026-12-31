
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

MODEL_DIR = os.path.join(
    PROJECT_ROOT,
    "ml-model",
    "saved_models"
)

os.makedirs(MODEL_DIR, exist_ok=True)

# Train a separate model for each machine
machine_ids = [1, 2]

features = [
    "voltage",
    "power_kw",
    "energy_kwh"
]

query = """
SELECT
    machine_id,
    voltage,
    power_kw,
    energy_kwh,
    timestamp
FROM energy_readings
WHERE machine_id = :machine_id
AND ABS(
    energy_kwh - (power_kw * 5.0 / 3600.0)
) < 0.00001
ORDER BY timestamp ASC
"""

for machine_id in machine_ids:

    with engine.connect() as connection:
        df = pd.read_sql(
            text(query),
            connection,
            params={"machine_id": machine_id}
        )

    if len(df) < 50:
        print(
            f"Skipping Machine {machine_id}: "
            f"only {len(df)} readings available."
        )
        continue

    X = df[features].copy()

    if X.isnull().any().any():
        raise ValueError(
            f"Machine {machine_id} contains missing feature values."
        )

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    model.fit(X)

    df["anomaly"] = model.predict(X)

    anomaly_count = (df["anomaly"] == -1).sum()
    normal_count = (df["anomaly"] == 1).sum()

    print(f"\nMachine {machine_id} Training Completed!")
    print(f"Total readings: {len(df)}")
    print(f"Normal readings: {normal_count}")
    print(f"Anomalies detected: {anomaly_count}")

    print("\nDetected anomalies:")

    print(
        df[df["anomaly"] == -1][
            ["timestamp", "power_kw"]
        ].to_string(index=False)
    )

    model_path = os.path.join(
        MODEL_DIR,
        f"anomaly_model_machine_{machine_id}.pkl"
    )

    joblib.dump(
        {
            "model": model,
            "features": features,
            "machine_id": machine_id
        },
        model_path
    )

    print(f"Model saved: {model_path}")

print("\nAll available machine models trained successfully!")
