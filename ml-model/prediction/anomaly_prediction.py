
import os
import joblib
import pandas as pd

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

MODEL_DIR = os.path.join(
    PROJECT_ROOT,
    "ml-model",
    "saved_models"
)


def detect_anomaly(machine_id, voltage, power_kw, energy_kwh):

    model_path = os.path.join(
        MODEL_DIR,
        f"anomaly_model_machine_{machine_id}.pkl"
    )

    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Anomaly model not found for machine {machine_id}"
        )

    saved_data = joblib.load(model_path)

    model = saved_data["model"]
    features = saved_data["features"]

    input_data = pd.DataFrame([{
        "voltage": voltage,
        "power_kw": power_kw,
        "energy_kwh": energy_kwh
    }])

    input_data = input_data[features]

    prediction = model.predict(input_data)
    score = model.decision_function(input_data)

    return {
        "status": "Anomaly" if prediction[0] == -1 else "Normal",
        "anomaly_score": round(float(score[0]), 6)
    }
