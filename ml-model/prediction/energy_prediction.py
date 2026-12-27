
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
    "energy_model.pkl"
)

saved_data = joblib.load(MODEL_PATH)

model = saved_data["model"]
FEATURES = saved_data["features"]


def predict_energy(
    hour,
    minute,
    power_lag_1,
    power_lag_2,
    power_lag_3,
    power_rolling_mean_3
):
    input_data = pd.DataFrame([{
        "hour": hour,
        "minute": minute,
        "power_lag_1": power_lag_1,
        "power_lag_2": power_lag_2,
        "power_lag_3": power_lag_3,
        "power_rolling_mean_3": power_rolling_mean_3
    }])

    input_data = input_data[FEATURES]

    prediction = model.predict(input_data)

    return round(float(prediction[0]), 2)
