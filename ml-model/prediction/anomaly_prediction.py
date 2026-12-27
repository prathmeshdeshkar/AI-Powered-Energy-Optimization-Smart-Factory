
import os
import joblib
import pandas as pd

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "ml-model",
    "saved_models",
    "anomaly_model.pkl"
)

saved_data = joblib.load(MODEL_PATH)

model = saved_data["model"]
FEATURES = saved_data["features"]


def detect_anomaly(voltage, power_kw, energy_kwh):

    input_data = pd.DataFrame([{
        "voltage": voltage,
        "power_kw": power_kw,
        "energy_kwh": energy_kwh
    }])

    input_data = input_data[FEATURES]

    prediction = model.predict(input_data)

    if prediction[0] == -1:
        return "Anomaly"

    return "Normal"
