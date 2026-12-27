
import os
import sys
import joblib
import pandas as pd
import numpy as np

from sqlalchemy import text
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

# Project paths
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

BACKEND_PATH = os.path.join(PROJECT_ROOT, "backend")
sys.path.insert(0, BACKEND_PATH)

from database import engine

# Fetch the verified dataset
query = """
SELECT
    machine_id,
    power_kw,
    timestamp
FROM energy_readings
WHERE machine_id = 1
AND DATE(timestamp) = '2026-12-01'
ORDER BY timestamp ASC
"""

with engine.connect() as connection:
    df = pd.read_sql(text(query), connection)

# Validate dataset
if len(df) != 100:
    raise ValueError(f"Expected 100 readings, found {len(df)}")

df["timestamp"] = pd.to_datetime(df["timestamp"])

if df["timestamp"].duplicated().any():
    raise ValueError("Duplicate timestamps found.")

intervals = df["timestamp"].diff().dropna()

if not (intervals == pd.Timedelta(minutes=5)).all():
    raise ValueError("Readings are not consistently 5 minutes apart.")

# Create time features
df["hour"] = df["timestamp"].dt.hour
df["minute"] = df["timestamp"].dt.minute

# Create historical power features
df["power_lag_1"] = df["power_kw"].shift(1)
df["power_lag_2"] = df["power_kw"].shift(2)
df["power_lag_3"] = df["power_kw"].shift(3)

df["power_rolling_mean_3"] = (
    df["power_kw"].shift(1).rolling(3).mean()
)

# Remove rows without historical values
df = df.dropna().reset_index(drop=True)

features = [
    "hour",
    "minute",
    "power_lag_1",
    "power_lag_2",
    "power_lag_3",
    "power_rolling_mean_3"
]

target = "power_kw"

X = df[features]
y = df[target]

# Chronological 80/20 split (no shuffling)
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

# Train model
model = RandomForestRegressor(
    n_estimators=200,
    max_depth=8,
    min_samples_leaf=2,
    random_state=42
)

model.fit(X_train, y_train)

# Model predictions
predictions = model.predict(X_test)

# Evaluate model
mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))

# Persistence baseline: predict using previous reading
baseline_predictions = X_test["power_lag_1"]

baseline_mae = mean_absolute_error(y_test, baseline_predictions)
baseline_rmse = np.sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

print("\nModel training completed!")
print(f"Original records: 100")
print(f"Records after lag features: {len(df)}")
print(f"Training records: {len(X_train)}")
print(f"Testing records: {len(X_test)}")

print("\nRandom Forest Results")
print(f"MAE: {mae:.2f} kW")
print(f"RMSE: {rmse:.2f} kW")

print("\nPersistence Baseline Results")
print(f"MAE: {baseline_mae:.2f} kW")
print(f"RMSE: {baseline_rmse:.2f} kW")

# Save trained model and feature names
MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "ml-model",
    "saved_models",
    "energy_model.pkl"
)

os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

joblib.dump(
    {
        "model": model,
        "features": features
    },
    MODEL_PATH
)

print(f"\nModel saved at: {MODEL_PATH}")
