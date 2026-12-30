
from pathlib import Path

import joblib
import pandas as pd


# Locate trained model
PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "ml-model"
    / "saved_models"
    / "failure_model.pkl"
)

FAILURE_THRESHOLD = 0.40

FEATURES = [
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]


# Load trained model
if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Failure model not found: {MODEL_PATH}"
    )

failure_model = joblib.load(MODEL_PATH)


def predict_machine_failure(machine_data: dict):

    # Validate input features
    missing_features = [
        feature
        for feature in FEATURES
        if feature not in machine_data
    ]

    if missing_features:
        raise ValueError(
            f"Missing features: {missing_features}"
        )

    # Prepare input
    input_data = pd.DataFrame(
        [{feature: machine_data[feature] for feature in FEATURES}]
    )

    # Predict failure probability
    probability = failure_model.predict_proba(
        input_data
    )[0][1]

    failure_detected = probability >= FAILURE_THRESHOLD

    return {
        "failure_probability": round(float(probability), 4),
        "failure_probability_percent": round(
            float(probability * 100), 2
        ),
        "failure_predicted": bool(failure_detected),
        "risk_level": (
            "High" if failure_detected else "Low"
        ),
        "threshold": FAILURE_THRESHOLD,
    }
